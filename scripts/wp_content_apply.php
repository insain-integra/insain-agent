<?php
/**
 * Применение пакета scripts/wp_content_sync.py внутри wp-cli eval-file:
 *   sudo -u www-data wp eval-file /tmp/wp_content_apply.php /tmp/manifest.json --path=/var/www/insain.ru
 *
 * Режимы action:
 *   - apply_ops (push, replace, term) с apply=false (dry-run) или apply=true;
 *   - restore с backup_path и apply=false (dry-run) или apply=true.
 */
if (!defined('ABSPATH')) {
    exit(1);
}

function wp_content_stop($msg) {
    fwrite(STDERR, "стоп: {$msg}\n");
    exit(1);
}

function wp_content_encode_json($value) {
    $json = wp_json_encode($value, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    if ($json === false) {
        wp_content_stop('ошибка wp_json_encode');
    }
    return $json;
}

function wp_content_is_supplier_sku($sku) {
    return is_string($sku) && preg_match('/^(?:prg|dbp)/i', trim($sku)) === 1;
}

function wp_content_scan_shortcodes($text) {
    $tokens = array();
    $pos = 0;
    $n = strlen($text);
    while ($pos < $n) {
        if (!preg_match('/\[(\/?)((?:vc|porto)_[a-z0-9_]+)\b/i', $text, $m, PREG_OFFSET_CAPTURE, $pos)) {
            break;
        }
        $is_close = $m[1][0] !== '';
        $tag = strtolower($m[2][0]);
        $cursor = $m[0][1] + strlen($m[0][0]);
        if ($is_close) {
            while ($cursor < $n && ctype_space($text[$cursor])) {
                $cursor++;
            }
            if ($cursor >= $n || $text[$cursor] !== ']') {
                return array($tokens, "незакрытый закрывающий шорткод [/{$tag}]");
            }
            $tokens[] = array('close', $tag);
            $pos = $cursor + 1;
            continue;
        }

        $in_quote = null;
        $closed = false;
        while ($cursor < $n) {
            $ch = $text[$cursor];
            if ($ch === ']' && $in_quote !== null) {
                return array($tokens, "незакрытая кавычка внутри шорткода [{$tag}]");
            }
            if ($ch === ']') {
                $closed = true;
                break;
            }
            if ($ch === '"' || $ch === "'") {
                if ($in_quote === null) {
                    $in_quote = $ch;
                } elseif ($in_quote === $ch) {
                    $in_quote = null;
                }
            } elseif ($ch === '[' && $in_quote === null) {
                return array($tokens, "незакрытый шорткод [{$tag}] перед '['");
            }
            $cursor++;
        }
        if (!$closed) {
            return array($tokens, "незакрытый шорткод [{$tag}]");
        }
        if ($in_quote !== null) {
            return array($tokens, "незакрытая кавычка в шорткоде [{$tag}]");
        }
        $tokens[] = array('open', $tag);
        $pos = $cursor + 1;
    }
    return array($tokens, null);
}

function wp_content_check_shortcode_balance($before, $after) {
    list($t_before, $e_before) = wp_content_scan_shortcodes($before);
    list($t_after, $e_after) = wp_content_scan_shortcodes($after);
    if ($e_after !== null) {
        return array(false, $e_after);
    }
    if ($e_before !== null && $t_before !== $t_after) {
        return array(false, 'изменилась структура шорткодов [vc_…]/[porto_…]');
    }
    if ($t_before !== $t_after) {
        return array(
            false,
            'нарушен баланс шорткодов [vc_…]/[porto_…]: было ' . count($t_before) . ', стало ' . count($t_after)
        );
    }
    return array(true, 'ok');
}

function wp_content_apply_replacements($content, $pairs) {
    if (!is_array($pairs) || count($pairs) === 0) {
        wp_content_stop('пустой список замен pairs');
    }
    $current = $content;
    foreach ($pairs as $pair) {
        if (!is_array($pair) || count($pair) !== 2) {
            wp_content_stop('некорректная пара замены');
        }
        $old = (string) $pair[0];
        $new = (string) $pair[1];
        if ($old === '') {
            wp_content_stop('пустая искомая строка в replace');
        }
        $count = substr_count($current, $old);
        if ($count !== 1) {
            wp_content_stop("для замены «{$old}» найдено {$count} вхождений (ожидалось ровно 1)");
        }
        $pos = strpos($current, $old);
        $current = substr_replace($current, $new, $pos, strlen($old));
    }
    list($ok, $reason) = wp_content_check_shortcode_balance($content, $current);
    if (!$ok) {
        wp_content_stop($reason);
    }
    return $current;
}

function wp_content_line_diff_summary($before, $after) {
    if ($before === $after) {
        return array('changed' => false, 'lines' => array('без изменений'));
    }
    $b_lines = preg_split("/\r\n|\n|\r/", $before);
    $a_lines = preg_split("/\r\n|\n|\r/", $after);
    $max = max(count($b_lines), count($a_lines));
    $preview = array();
    for ($i = 0; $i < $max; $i++) {
        $bl = isset($b_lines[$i]) ? $b_lines[$i] : null;
        $al = isset($a_lines[$i]) ? $a_lines[$i] : null;
        if ($bl === $al) {
            continue;
        }
        if ($bl !== null) {
            $preview[] = '- ' . (strlen($bl) > 160 ? substr($bl, 0, 160) . '…' : $bl);
        }
        if ($al !== null) {
            $preview[] = '+ ' . (strlen($al) > 160 ? substr($al, 0, 160) . '…' : $al);
        }
        if (count($preview) >= 12) {
            $preview[] = '…';
            break;
        }
    }
    return array('changed' => true, 'lines' => $preview);
}

function wp_content_yoast_keys() {
    return array('_yoast_wpseo_title', '_yoast_wpseo_metadesc', '_yoast_wpseo_focuskw');
}

function wp_content_product_meta_keys() {
    return array('_insain_price_from', '_insain_price_to', '_insain_offer_count');
}

function wp_content_validate_price_meta($key, $val) {
    $str = trim((string) $val);
    if (!preg_match('/^\d+(?:\.\d+)?$/', $str) || (float) $str <= 0.0) {
        wp_content_stop("некорректное значение {$key}: «{$val}» (ожидается положительное число)");
    }
}

function wp_content_validate_offer_count_meta($key, $val) {
    $str = trim((string) $val);
    if (!preg_match('/^\d+$/', $str) || (int) $str <= 0) {
        wp_content_stop("некорректное значение {$key}: «{$val}» (ожидается положительное целое)");
    }
}

function wp_content_snapshot_meta($post_id, $keys) {
    $snap = array();
    foreach ($keys as $key) {
        $exists = metadata_exists('post', $post_id, $key);
        $val = $exists ? (string) get_post_meta($post_id, $key, true) : '';
        $snap[$key] = array('exists' => $exists, 'value' => $val);
    }
    return $snap;
}

function wp_content_backup_path($tag) {
    $clean = preg_replace('/[^A-Za-z0-9._-]+/', '-', (string) $tag);
    $clean = trim($clean, '-');
    if ($clean === '') {
        $clean = 'sync';
    }
    $stamp = gmdate('Ymd-Hi');
    $path = "/tmp/wp-content-{$clean}-{$stamp}.json";
    if (file_exists($path)) {
        $path = "/tmp/wp-content-{$clean}-{$stamp}-" . gmdate('s') . '.json';
    }
    return $path;
}

function wp_content_run_restore($package) {
    $backup_path = isset($package['backup_path']) ? (string) $package['backup_path'] : '';
    $apply = !empty($package['apply']);
    if ($backup_path === '' || !is_readable($backup_path)) {
        wp_content_stop("нечитаемый файл бэкапа: {$backup_path}");
    }
    $backup = json_decode(file_get_contents($backup_path), true);
    if (!is_array($backup)) {
        wp_content_stop("некорректный JSON бэкапа: {$backup_path}");
    }
    $posts = isset($backup['posts']) && is_array($backup['posts']) ? $backup['posts'] : array();
    $terms = isset($backup['terms']) && is_array($backup['terms']) ? $backup['terms'] : array();
    if (!$posts && !$terms) {
        wp_content_stop("в бэкапе нет записей и рубрик: {$backup_path}");
    }

    echo "restore {$backup_path}: posts=" . count($posts) . ', terms=' . count($terms)
        . ($apply ? " (запись в БД)\n" : " (dry-run, без записи)\n");

    foreach ($posts as $p) {
        $pid = (int) $p['post_id'];
        $cur = get_post($pid);
        if (!$cur) {
            wp_content_stop("запись {$pid} не найдена в БД");
        }
        $diff = wp_content_line_diff_summary((string) $cur->post_content, (string) $p['post_content']);
        echo "  post {$pid} ({$cur->post_type}): content " . ($diff['changed'] ? 'изменится' : 'совпадает') . "\n";
    }
    foreach ($terms as $t) {
        $tid = (int) $t['term_id'];
        $tax = (string) $t['taxonomy'];
        $term = get_term($tid, $tax);
        if (!$term || is_wp_error($term)) {
            wp_content_stop("терм {$tax}:{$tid} не найден в БД");
        }
        $cur_desc = (string) get_term_field('description', $tid, $tax, 'raw');
        $diff = wp_content_line_diff_summary($cur_desc, (string) $t['description']);
        echo "  term {$tax}:{$tid}: description " . ($diff['changed'] ? 'изменится' : 'совпадает') . "\n";
    }

    if (!$apply) {
        return;
    }

    wp_set_current_user(1);
    $yoast_changed = false;

    foreach ($posts as $p) {
        $pid = (int) $p['post_id'];
        $update = array(
            'ID' => $pid,
            'post_content' => (string) $p['post_content'],
            'post_excerpt' => (string) $p['post_excerpt'],
            'post_title' => (string) $p['post_title'],
        );
        $res = wp_update_post(wp_slash($update), true);
        if (is_wp_error($res)) {
            wp_content_stop("ошибка отката записи {$pid}: " . $res->get_error_message());
        }
        $fresh = get_post($pid);
        $content_ok = $fresh && $fresh->post_content === (string) $p['post_content']
            && $fresh->post_excerpt === (string) $p['post_excerpt']
            && $fresh->post_title === (string) $p['post_title'];
        if (!$content_ok) {
            wp_content_stop("откат post {$pid}: байт-в-байт match=no");
        }

        $meta_ok = true;
        if (!empty($p['meta']) && is_array($p['meta'])) {
            foreach ($p['meta'] as $key => $entry) {
                $had = !empty($entry['exists']);
                $old_val = isset($entry['value']) ? (string) $entry['value'] : '';
                if ($had) {
                    update_post_meta($pid, $key, wp_slash($old_val));
                    if ((string) get_post_meta($pid, $key, true) !== $old_val) {
                        $meta_ok = false;
                    }
                } else {
                    delete_post_meta($pid, $key);
                    if (metadata_exists('post', $pid, $key)) {
                        $meta_ok = false;
                    }
                }
                if (in_array($key, wp_content_yoast_keys(), true)) {
                    $yoast_changed = true;
                }
            }
        }
        if (!$meta_ok) {
            wp_content_stop("откат meta post {$pid}: match=no");
        }
        echo "  post {$pid}: restored match=yes\n";
    }

    foreach ($terms as $t) {
        $tid = (int) $t['term_id'];
        $tax = (string) $t['taxonomy'];
        $desc = (string) $t['description'];
        remove_filter('pre_term_description', 'wp_filter_kses');
        $r = wp_update_term($tid, $tax, array('description' => $desc));
        if (is_wp_error($r)) {
            wp_content_stop("ошибка отката терма {$tax}:{$tid}: " . $r->get_error_message());
        }
        $got = (string) get_term_field('description', $tid, $tax, 'raw');
        if ($got !== $desc) {
            wp_content_stop("откат term {$tax}:{$tid}: match=no");
        }
        echo "  term {$tax}:{$tid}: restored match=yes\n";
    }

    wp_cache_flush();
    echo 'yoast_changed=' . ($yoast_changed ? '1' : '0') . "\n";
}

function wp_content_run_apply_ops($package) {
    $apply = !empty($package['apply']);
    $allow_supplier = !empty($package['allow_supplier']);
    $tag = isset($package['tag']) ? (string) $package['tag'] : 'sync';
    $ops = isset($package['operations']) && is_array($package['operations']) ? $package['operations'] : array();
    if (!$ops) {
        wp_content_stop('в пакете пустой список operations');
    }

    $plan = array();
    $backup_posts = array();
    $backup_terms = array();

    // Фаза 1: полная проверка всех объектов и вычисление diff до любой записи в БД.
    foreach ($ops as $idx => $op) {
        $kind = isset($op['op']) ? (string) $op['op'] : '';
        if ($kind === 'push' || $kind === 'replace') {
            $pid = isset($op['post_id']) ? (int) $op['post_id'] : 0;
            $post = get_post($pid);
            if (!$post) {
                wp_content_stop("запись {$pid} (операция #{$idx}) не найдена");
            }
            $sku = (string) get_post_meta($pid, '_sku', true);
            if (in_array($post->post_type, array('product', 'product_variation'), true)
                && wp_content_is_supplier_sku($sku)
                && !$allow_supplier
            ) {
                wp_content_stop(
                    "запись {$pid} имеет SKU поставщика «{$sku}» (prg/dbp) — для правки нужен явный флаг --allow-supplier"
                );
            }

            $old_content = (string) $post->post_content;
            $old_excerpt = (string) $post->post_excerpt;
            $old_title = (string) $post->post_title;

            $new_content = $old_content;
            $new_excerpt = $old_excerpt;
            $new_title = $old_title;
            $content_touched = false;
            $excerpt_touched = false;
            $title_touched = false;
            $repl_count = 0;

            if ($kind === 'push') {
                if (array_key_exists('content', $op)) {
                    $new_content = (string) $op['content'];
                    $content_touched = true;
                }
                if (array_key_exists('excerpt', $op)) {
                    $new_excerpt = (string) $op['excerpt'];
                    $excerpt_touched = true;
                }
                if (array_key_exists('post_title', $op)) {
                    $new_title = (string) $op['post_title'];
                    $title_touched = true;
                }
            } else {
                $pairs = isset($op['pairs']) ? $op['pairs'] : array();
                $new_content = wp_content_apply_replacements($old_content, $pairs);
                $content_touched = true;
                $repl_count = count($pairs);
            }

            $meta_updates = isset($op['meta']) && is_array($op['meta']) ? $op['meta'] : array();
            foreach ($meta_updates as $mk => $mv) {
                if (in_array($mk, wp_content_product_meta_keys(), true)) {
                    if ($post->post_type !== 'product') {
                        wp_content_stop("мета {$mk} допускается только для товаров product (post {$pid}: {$post->post_type})");
                    }
                    if ($mk === '_insain_offer_count') {
                        wp_content_validate_offer_count_meta($mk, $mv);
                    } else {
                        wp_content_validate_price_meta($mk, $mv);
                    }
                }
            }
            $extra_keys = $post->post_type === 'product' ? wp_content_product_meta_keys() : array();
            $meta_keys = array_values(array_unique(array_merge(wp_content_yoast_keys(), $extra_keys, array_keys($meta_updates))));
            $meta_before = wp_content_snapshot_meta($pid, $meta_keys);

            if (!isset($backup_posts[$pid])) {
                $backup_posts[$pid] = array(
                    'post_id' => $pid,
                    'post_type' => $post->post_type,
                    'post_content' => $old_content,
                    'post_excerpt' => $old_excerpt,
                    'post_title' => $old_title,
                    'meta' => $meta_before,
                );
            }

            $plan[] = array(
                'op' => $kind,
                'post_id' => $pid,
                'post_type' => $post->post_type,
                'sku' => $sku,
                'old_content' => $old_content,
                'new_content' => $new_content,
                'content_touched' => $content_touched,
                'old_excerpt' => $old_excerpt,
                'new_excerpt' => $new_excerpt,
                'excerpt_touched' => $excerpt_touched,
                'old_title' => $old_title,
                'new_title' => $new_title,
                'title_touched' => $title_touched,
                'repl_count' => $repl_count,
                'meta_before' => $meta_before,
                'meta_updates' => $meta_updates,
            );
        } elseif ($kind === 'term') {
            $tax = isset($op['taxonomy']) ? (string) $op['taxonomy'] : 'product_cat';
            $tid = isset($op['term_id']) ? (int) $op['term_id'] : 0;
            $term = get_term($tid, $tax);
            if (!$term || is_wp_error($term)) {
                wp_content_stop("терм {$tax}:{$tid} (операция #{$idx}) не найден");
            }
            $old_desc = (string) get_term_field('description', $tid, $tax, 'raw');
            $new_desc = (string) $op['description'];
            if (!isset($backup_terms["{$tax}:{$tid}"])) {
                $backup_terms["{$tax}:{$tid}"] = array(
                    'taxonomy' => $tax,
                    'term_id' => $tid,
                    'name' => $term->name,
                    'description' => $old_desc,
                );
            }
            $plan[] = array(
                'op' => 'term',
                'taxonomy' => $tax,
                'term_id' => $tid,
                'name' => $term->name,
                'old_description' => $old_desc,
                'new_description' => $new_desc,
            );
        } else {
            wp_content_stop("неизвестный op #{$idx}: {$kind}");
        }
    }

    echo ($apply ? 'apply' : 'dry-run') . ': операций ' . count($plan) . "\n";
    foreach ($plan as $item) {
        if ($item['op'] === 'term') {
            $diff = wp_content_line_diff_summary($item['old_description'], $item['new_description']);
            echo "  term {$item['taxonomy']}:{$item['term_id']} «{$item['name']}»: "
                . strlen($item['old_description']) . ' -> ' . strlen($item['new_description']) . " байт\n";
            if ($diff['changed']) {
                foreach ($diff['lines'] as $ln) {
                    echo "    {$ln}\n";
                }
            } else {
                echo "    diff пустой\n";
            }
            continue;
        }

        $sku_info = $item['sku'] !== '' ? " sku={$item['sku']}" : '';
        $extra = $item['op'] === 'replace' ? " replacements={$item['repl_count']} shortcodes=ok" : '';
        echo "  {$item['op']} post {$item['post_id']} ({$item['post_type']}{$sku_info}){$extra}\n";
        if ($item['content_touched']) {
            $diff = wp_content_line_diff_summary($item['old_content'], $item['new_content']);
            echo '    post_content: ' . strlen($item['old_content']) . ' -> ' . strlen($item['new_content']) . " байт\n";
            if ($diff['changed']) {
                foreach ($diff['lines'] as $ln) {
                    echo "      {$ln}\n";
                }
            } else {
                echo "      diff пустой\n";
            }
        }
        if ($item['excerpt_touched']) {
            echo '    post_excerpt: ' . strlen($item['old_excerpt']) . ' -> ' . strlen($item['new_excerpt']) . " байт\n";
        }
        if ($item['title_touched']) {
            echo "    post_title: «{$item['old_title']}» -> «{$item['new_title']}»\n";
        }
        foreach ($item['meta_updates'] as $k => $v) {
            $b = $item['meta_before'][$k];
            $b_str = $b['exists'] ? "«{$b['value']}»" : '(не было)';
            echo "    meta {$k}: {$b_str} -> «{$v}»\n";
        }
    }

    if (!$apply) {
        return;
    }

    $backup_path = wp_content_backup_path($tag);
    $backup_payload = array(
        'schema_version' => 1,
        'created_at' => gmdate('c'),
        'tag' => $tag,
        'posts' => array_values($backup_posts),
        'terms' => array_values($backup_terms),
    );
    if (file_put_contents($backup_path, wp_content_encode_json($backup_payload)) === false) {
        wp_content_stop("не удалось записать бэкап {$backup_path}");
    }
    echo "бэкап: {$backup_path}\n";

    wp_set_current_user(1);
    $yoast_changed = false;

    foreach ($plan as $item) {
        if ($item['op'] === 'term') {
            $tid = $item['term_id'];
            $tax = $item['taxonomy'];
            $desc = $item['new_description'];
            remove_filter('pre_term_description', 'wp_filter_kses');
            $r = wp_update_term($tid, $tax, array('description' => $desc));
            if (is_wp_error($r)) {
                wp_content_stop("ошибка обновления term {$tax}:{$tid} (откат: restore --backup {$backup_path}): " . $r->get_error_message());
            }
            $got = (string) get_term_field('description', $tid, $tax, 'raw');
            $match = ($got === $desc) ? 'yes' : 'no';
            echo "  term {$tax}:{$tid}: match={$match}\n";
            if ($match !== 'yes') {
                wp_content_stop("проверка term {$tax}:{$tid} не совпала (откат: restore --backup {$backup_path})");
            }
            continue;
        }

        $pid = $item['post_id'];
        if ($item['content_touched'] || $item['excerpt_touched'] || $item['title_touched']) {
            $update = array('ID' => $pid);
            if ($item['content_touched']) {
                $update['post_content'] = $item['new_content'];
            }
            if ($item['excerpt_touched']) {
                $update['post_excerpt'] = $item['new_excerpt'];
            }
            if ($item['title_touched']) {
                $update['post_title'] = $item['new_title'];
            }
            $res = wp_update_post(wp_slash($update), true);
            if (is_wp_error($res)) {
                wp_content_stop("ошибка обновления post {$pid} (откат: restore --backup {$backup_path}): " . $res->get_error_message());
            }
            $fresh = get_post($pid);
            $ok = (bool) $fresh;
            if ($ok && $item['content_touched'] && $fresh->post_content !== $item['new_content']) {
                $ok = false;
            }
            if ($ok && $item['excerpt_touched'] && $fresh->post_excerpt !== $item['new_excerpt']) {
                $ok = false;
            }
            if ($ok && $item['title_touched'] && $fresh->post_title !== $item['new_title']) {
                $ok = false;
            }
            $match = $ok ? 'yes' : 'no';
            echo "  post {$pid}: match={$match}\n";
            if ($match !== 'yes') {
                wp_content_stop("проверка post {$pid} не совпала (откат: restore --backup {$backup_path})");
            }
        }

        foreach ($item['meta_updates'] as $key => $val) {
            update_post_meta($pid, $key, wp_slash((string) $val));
            $got = (string) get_post_meta($pid, $key, true);
            $match = ($got === (string) $val) ? 'yes' : 'no';
            echo "  meta {$pid} {$key}: match={$match}\n";
            if ($match !== 'yes') {
                wp_content_stop("проверка meta {$pid} {$key} не совпала (откат: restore --backup {$backup_path})");
            }
            if (in_array($key, wp_content_yoast_keys(), true)) {
                $yoast_changed = true;
            }
        }
    }

    wp_cache_flush();
    echo 'yoast_changed=' . ($yoast_changed ? '1' : '0') . "\n";
}

$manifest_path = isset($args[0]) ? $args[0] : '';
if ($manifest_path === '' || !is_readable($manifest_path)) {
    wp_content_stop("нет читаемого файла манифеста: {$manifest_path}");
}
$package = json_decode(file_get_contents($manifest_path), true);
if (!is_array($package) || empty($package['action'])) {
    wp_content_stop('манифест не является JSON или отсутствует action');
}

if ($package['action'] === 'apply_ops') {
    wp_content_run_apply_ops($package);
} elseif ($package['action'] === 'restore') {
    wp_content_run_restore($package);
} else {
    wp_content_stop("неизвестный action: {$package['action']}");
}
