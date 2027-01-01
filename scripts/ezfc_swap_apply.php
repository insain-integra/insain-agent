<?php
/**
 * Пакетный swap ezfc_form_id между боевыми формами ezFC (старый JS) и принятыми копиями (API).
 *
 * Запуск на VDS:
 *   sudo -u www-data wp eval-file /tmp/ezfc_swap_apply.php /tmp/ezfc-swap-pkg.json [check|apply] [allow-drift] --path=/var/www/insain.ru
 *   sudo -u www-data wp eval-file /tmp/ezfc_swap_apply.php restore /tmp/ezfc-swap-backup.json [apply] --path=/var/www/insain.ru
 *
 * Режимы:
 *   - check (по умолчанию) — проверка пар, готовности копий и дрейфа опций; ничего не пишет.
 *   - apply — сохраняет JSON-бэкап в /tmp/ezfc-swap-<batch>-<UTC>.json, переключает ezfc_form_id
 *     на опубликованных товарах (live_form -> copy_form) и на черновиках-копиях (copy_form -> live_form),
 *     чтобы старые формы оставались на черновиках для сравнения и мгновенного отката.
 *   - restore <backup> [apply] — показ (без apply) или полный возврат ezfc_form_id из бэкапа.
 *
 * Запись идёт только через стандартный WordPress API update_post_meta + wp_cache_flush.
 */
if (!defined('ABSPATH')) {
    exit(1);
}

function ezfc_swap_stop($msg) {
    fwrite(STDERR, "стоп: {$msg}\n");
    exit(1);
}

function ezfc_swap_load_json($path) {
    if ($path === '' || !is_readable($path)) {
        ezfc_swap_stop("не читается файл: {$path}");
    }
    $data = json_decode(file_get_contents($path), true);
    if (!is_array($data)) {
        ezfc_swap_stop("файл не JSON: {$path}");
    }
    return $data;
}

function ezfc_swap_norm_options($options) {
    if (!is_array($options)) {
        return array();
    }
    $out = array();
    foreach ($options as $opt) {
        if (!is_array($opt)) {
            continue;
        }
        $val = isset($opt['value']) ? trim((string) $opt['value']) : '';
        $txt = isset($opt['text']) ? trim((string) $opt['text']) : '';
        $out[] = $val . '::' . $txt;
    }
    return $out;
}

function ezfc_swap_collect_elements($wpdb, $elements_table, $form_id) {
    $rows = $wpdb->get_results($wpdb->prepare(
        "SELECT id, e_id, position, data FROM {$elements_table} WHERE f_id = %d ORDER BY position, id",
        (int) $form_id
    ), ARRAY_A);
    $elements = array();
    foreach ($rows ?: array() as $row) {
        $data = json_decode($row['data'], true);
        if (!is_array($data)) {
            continue;
        }
        $row['parsed'] = $data;
        $elements[] = $row;
    }
    return $elements;
}

function ezfc_swap_check_drift($live_elements, $copy_elements) {
    $live_opts = array();
    foreach ($live_elements as $el) {
        $d = $el['parsed'];
        $name = isset($d['name']) ? (string) $d['name'] : '';
        if ($name !== '' && isset($d['options']) && is_array($d['options']) && count($d['options']) > 0) {
            $live_opts[$name] = ezfc_swap_norm_options($d['options']);
        }
    }
    $copy_opts = array();
    foreach ($copy_elements as $el) {
        $d = $el['parsed'];
        $name = isset($d['name']) ? (string) $d['name'] : '';
        if ($name !== '' && isset($d['options']) && is_array($d['options']) && count($d['options']) > 0) {
            $copy_opts[$name] = ezfc_swap_norm_options($d['options']);
        }
    }

    $diffs = array();
    $all_names = array_unique(array_merge(array_keys($live_opts), array_keys($copy_opts)));
    sort($all_names);
    foreach ($all_names as $name) {
        $l = isset($live_opts[$name]) ? $live_opts[$name] : null;
        $c = isset($copy_opts[$name]) ? $copy_opts[$name] : null;
        if ($l === null) {
            $diffs[] = "{$name}: только в копии (" . count($c) . " опций)";
        } elseif ($c === null) {
            $diffs[] = "{$name}: только в боевой (" . count($l) . " опций)";
        } elseif ($l !== $c) {
            $only_live = array_values(array_diff($l, $c));
            $only_copy = array_values(array_diff($c, $l));
            $parts = array();
            if ($only_live) {
                $parts[] = '-live(' . count($only_live) . '): ' . implode(', ', array_slice($only_live, 0, 3));
            }
            if ($only_copy) {
                $parts[] = '+copy(' . count($only_copy) . '): ' . implode(', ', array_slice($only_copy, 0, 3));
            }
            if (!$parts) {
                $parts[] = 'изменён порядок опций';
            }
            $diffs[] = "{$name}: " . implode('; ', $parts);
        }
    }
    return $diffs;
}

function ezfc_swap_check_form_options_diff($wpdb, $options_table, $live_id, $copy_id) {
    $diff = (int) $wpdb->get_var($wpdb->prepare(
        "SELECT COUNT(*) FROM (
            SELECT o1.o_id
            FROM {$options_table} o1
            LEFT JOIN {$options_table} o2 ON o2.f_id = %d AND o2.o_id = o1.o_id
            WHERE o1.f_id = %d AND (o2.o_id IS NULL OR o1.value != o2.value)
        ) t",
        (int) $copy_id,
        (int) $live_id
    ));
    return $diff;
}

function ezfc_swap_run_restore($backup_path, $apply) {
    $backup = ezfc_swap_load_json($backup_path);
    if (empty($backup['meta_changes']) || !is_array($backup['meta_changes'])) {
        ezfc_swap_stop('в бэкапе нет meta_changes');
    }

    echo "restore {$backup_path}, записей: " . count($backup['meta_changes']) . ', режим: ' . ($apply ? 'APPLY' : 'DRY-RUN') . "\n";
    foreach ($backup['meta_changes'] as $item) {
        $post_id = (int) $item['post_id'];
        $old_val = (string) $item['old_value'];
        $cur_val = (string) get_post_meta($post_id, 'ezfc_form_id', true);
        $status = get_post_status($post_id);
        $mark = ($cur_val === $old_val) ? '=' : '→';
        echo "  post {$post_id} ({$status}): ezfc_form_id '{$cur_val}' {$mark} '{$old_val}'\n";
        if ($apply && $cur_val !== $old_val) {
            update_post_meta($post_id, 'ezfc_form_id', $old_val);
        }
    }
    if ($apply) {
        wp_cache_flush();
        echo "откат выполнен, wp_cache_flush OK\n";
    }
    exit(0);
}

global $wpdb;
$forms_table = $wpdb->prefix . 'ezfc_forms';
$elements_table = $wpdb->prefix . 'ezfc_forms_elements';
$options_table = $wpdb->prefix . 'ezfc_forms_options';

$arg0 = isset($args[0]) ? (string) $args[0] : '';
if ($arg0 === 'restore') {
    $backup_path = isset($args[1]) ? (string) $args[1] : '';
    $apply = isset($args[2]) && $args[2] === 'apply';
    ezfc_swap_run_restore($backup_path, $apply);
}

$manifest = ezfc_swap_load_json($arg0);
$mode = isset($args[1]) ? (string) $args[1] : 'check';
$allow_drift = in_array('allow-drift', $args, true);
if (!in_array($mode, array('check', 'apply'), true)) {
    ezfc_swap_stop("неизвестный режим: {$mode} (ожидается check или apply)");
}
$apply = ($mode === 'apply');

if (empty($manifest['pairs']) || !is_array($manifest['pairs'])) {
    ezfc_swap_stop('в манифесте нет pairs');
}
$batch = isset($manifest['batch']) ? preg_replace('/[^a-zA-Z0-9_-]/', '', (string) $manifest['batch']) : 'batch';
if ($batch === '') {
    $batch = 'batch';
}

$errors = array();
$drift_pairs = array();
$plan = array();

echo "пакет {$batch}, пар: " . count($manifest['pairs']) . ', режим: ' . ($apply ? 'APPLY' : 'CHECK (dry-run)') . "\n";
echo "slug\tlive→copy\tpublish_posts\tdraft_post\tapi\tdisc_cwh\tgets\tmat\tdrift\tfopts_diff\n";

foreach ($manifest['pairs'] as $pair) {
    $slug = isset($pair['slug']) ? (string) $pair['slug'] : '?';
    $live = isset($pair['live_form']) ? (int) $pair['live_form'] : 0;
    $copy = isset($pair['copy_form']) ? (int) $pair['copy_form'] : 0;
    $draft_id = isset($pair['draft_product']) ? (int) $pair['draft_product'] : 0;

    if ($live <= 0 || $copy <= 0 || $live === $copy) {
        $errors[] = "{$slug}: некорректная пара live={$live}, copy={$copy}";
        continue;
    }

    $live_name = $wpdb->get_var($wpdb->prepare("SELECT name FROM {$forms_table} WHERE id = %d", $live));
    $copy_name = $wpdb->get_var($wpdb->prepare("SELECT name FROM {$forms_table} WHERE id = %d", $copy));
    if ($live_name === null) {
        $errors[] = "{$slug}: боевая форма {$live} не найдена";
        continue;
    }
    if ($copy_name === null) {
        $errors[] = "{$slug}: форма-копия {$copy} не найдена";
        continue;
    }

    $live_els = ezfc_swap_collect_elements($wpdb, $elements_table, $live);
    $copy_els = ezfc_swap_collect_elements($wpdb, $elements_table, $copy);

    $has_api = 0;
    $disc_total_cwh = 0;
    $disc_unit_cwh = 0;
    $gets_count = 0;
    $has_material = 0;
    foreach ($copy_els as $el) {
        $d = $el['parsed'];
        $name = isset($d['name']) ? (string) $d['name'] : '';
        if (isset($d['custom_calculation']) && strpos((string) $d['custom_calculation'], 'calcApi(') !== false) {
            $has_api++;
        }
        if ($name === 'sbtPriceTotalDiscount' && isset($d['calculate_when_hidden']) && (string) $d['calculate_when_hidden'] === '1') {
            $disc_total_cwh++;
        }
        if ($name === 'sbtPriceDiscount' && isset($d['calculate_when_hidden']) && (string) $d['calculate_when_hidden'] === '1') {
            $disc_unit_cwh++;
        }
        if (isset($d['GET']) && trim((string) $d['GET']) !== '') {
            $gets_count++;
        }
        if ($name === 'htmMaterial') {
            $html = isset($d['html']) ? (string) $d['html'] : '';
            if (strpos($html, 'data-material-table') !== false) {
                $has_material++;
            }
        }
    }
    $disc_ok = ($disc_total_cwh > 0 && $disc_unit_cwh > 0) ? 1 : 0;
    if ($has_api === 0) {
        $errors[] = "{$slug} (копия {$copy}): нет вызова calcApi(";
    }
    if (!$disc_ok) {
        $errors[] = "{$slug} (копия {$copy}): у sbtPriceTotalDiscount/sbtPriceDiscount calculate_when_hidden != 1";
    }
    if ($gets_count === 0) {
        $errors[] = "{$slug} (копия {$copy}): не прописаны GET-поля";
    }
    if ($has_material === 0) {
        $errors[] = "{$slug} (копия {$copy}): нет htmMaterial с data-material-table";
    }

    // Опубликованные товары на боевой форме
    $pub_posts = $wpdb->get_col($wpdb->prepare(
        "SELECT p.ID FROM {$wpdb->postmeta} m
         JOIN {$wpdb->posts} p ON p.ID = m.post_id
         WHERE m.meta_key = 'ezfc_form_id' AND m.meta_value = %s
           AND p.post_type = 'product' AND p.post_status = 'publish'
         ORDER BY p.ID",
        (string) $live
    ));
    $pub_posts = array_map('intval', $pub_posts ?: array());
    if (!$pub_posts) {
        $errors[] = "{$slug} (live {$live}): не найдено опубликованных товаров с ezfc_form_id={$live}";
    }

    // Проверка, что копия ещё не стоит на опубликованных товарах
    $copy_pub = $wpdb->get_col($wpdb->prepare(
        "SELECT p.ID FROM {$wpdb->postmeta} m
         JOIN {$wpdb->posts} p ON p.ID = m.post_id
         WHERE m.meta_key = 'ezfc_form_id' AND m.meta_value = %s
           AND p.post_type = 'product' AND p.post_status = 'publish'",
        (string) $copy
    ));
    if ($copy_pub) {
        $errors[] = "{$slug} (копия {$copy}): уже привязана к опубликованным товарам " . implode(',', $copy_pub);
    }

    // Черновик товара для swap (старая форма уходит на черновик)
    $draft_ok = false;
    if ($draft_id > 0) {
        $draft_status = get_post_status($draft_id);
        $draft_form = (string) get_post_meta($draft_id, 'ezfc_form_id', true);
        if (!in_array($draft_status, array('draft', 'private'), true)) {
            $errors[] = "{$slug}: черновик {$draft_id} имеет статус '{$draft_status}' (ожидается draft/private)";
        } elseif ($draft_form !== (string) $copy) {
            $errors[] = "{$slug}: у черновика {$draft_id} ezfc_form_id='{$draft_form}', ожидается '{$copy}'";
        } else {
            $draft_ok = true;
        }
    }

    $drift = ezfc_swap_check_drift($live_els, $copy_els);
    $fopts_diff = ezfc_swap_check_form_options_diff($wpdb, $options_table, $live, $copy);
    if ($drift) {
        $drift_pairs[$slug . " ({$live}→{$copy})"] = $drift;
    }

    echo sprintf(
        "%s\t%d→%d\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%d\n",
        $slug,
        $live,
        $copy,
        $pub_posts ? implode(',', $pub_posts) : '-',
        $draft_id > 0 ? (string) $draft_id : '-',
        $has_api,
        $disc_ok,
        $gets_count,
        $has_material > 0 ? 1 : 0,
        count($drift),
        $fopts_diff
    );

    $plan[] = array(
        'slug' => $slug,
        'live_form' => $live,
        'copy_form' => $copy,
        'publish_posts' => $pub_posts,
        'draft_product' => $draft_ok ? $draft_id : 0,
    );
}

if ($drift_pairs) {
    echo "\nДрейф опций (боевая vs копия):\n";
    foreach ($drift_pairs as $label => $lines) {
        echo "  {$label}:\n";
        foreach ($lines as $ln) {
            echo "    - {$ln}\n";
        }
    }
}

if ($errors) {
    echo "\nОшибки проверки:\n";
    foreach ($errors as $err) {
        echo "  ! {$err}\n";
    }
    ezfc_swap_stop('есть ошибки проверки (' . count($errors) . '), запись отменена');
}

if ($drift_pairs && $apply && !$allow_drift) {
    ezfc_swap_stop('обнаружен дрейф опций (' . count($drift_pairs) . ' пар) — проверьте diff или передайте allow-drift');
}

if (!$apply) {
    echo "\nCHECK OK: ошибок нет, дрейф=" . count($drift_pairs) . " пар. Запись не выполнялась.\n";
    exit(0);
}

// Формируем полный бэкап до записи
$meta_changes = array();
foreach ($plan as $item) {
    foreach ($item['publish_posts'] as $pid) {
        $meta_changes[] = array(
            'post_id' => $pid,
            'role' => 'publish',
            'slug' => $item['slug'],
            'meta_key' => 'ezfc_form_id',
            'old_value' => (string) $item['live_form'],
            'new_value' => (string) $item['copy_form'],
        );
    }
    if ($item['draft_product'] > 0) {
        $meta_changes[] = array(
            'post_id' => $item['draft_product'],
            'role' => 'draft',
            'slug' => $item['slug'],
            'meta_key' => 'ezfc_form_id',
            'old_value' => (string) $item['copy_form'],
            'new_value' => (string) $item['live_form'],
        );
    }
}

$backup_path = '/tmp/ezfc-swap-' . $batch . '-' . gmdate('Ymd-His') . '.json';
$backup_payload = array(
    'batch' => $batch,
    'created_utc' => gmdate('c'),
    'meta_changes' => $meta_changes,
);
if (file_put_contents($backup_path, wp_json_encode($backup_payload, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)) === false) {
    ezfc_swap_stop("не удалось записать бэкап {$backup_path}");
}
echo "\nбэкап: {$backup_path}\n";

foreach ($meta_changes as $ch) {
    update_post_meta((int) $ch['post_id'], 'ezfc_form_id', (string) $ch['new_value']);
    echo "записано post {$ch['post_id']} ({$ch['role']}, {$ch['slug']}): ezfc_form_id {$ch['old_value']} → {$ch['new_value']}\n";
}

wp_cache_flush();
echo "APPLY OK: обновлено записей " . count($meta_changes) . ", wp_cache_flush выполнен.\n";
