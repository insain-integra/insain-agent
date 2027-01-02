<?php
/**
 * Массовое включение custom_calculation_function_read_file=1 и пути wp-plugin/forms/<slug>.js
 * у элемента cjsCalc живых форм ezFC (задача todo/forms-read-file.md).
 *
 * Показ (dry-run по умолчанию, без записи в БД):
 *   sudo -u www-data wp eval-file /tmp/ezfc_read_file_apply.php --path=/var/www/insain.ru
 *
 * Запись (перед записью сохраняет бэкап в /tmp/ezfc-read-file-<UTC>.json):
 *   sudo -u www-data wp eval-file /tmp/ezfc_read_file_apply.php apply --path=/var/www/insain.ru
 *
 * Откат из бэкапа (без apply — показ; с apply — возврат исходных значений двух ключей):
 *   sudo -u www-data wp eval-file /tmp/ezfc_read_file_apply.php restore /tmp/ezfc-read-file-<UTC>.json [apply] --path=/var/www/insain.ru
 *
 * Инварианты:
 * - Меняются ТОЛЬКО ключи $allowed у одного элемента cjsCalc каждой целевой формы.
 * - Поле custom_calculation не очищается и не меняется.
 * - Формы $forbidden (10, 71, 72, 77, 134) и формы без опубликованной страницы/шорткода запрещены.
 */
if (!defined('ABSPATH')) {
    exit(1);
}

$allowed = array('custom_calculation_function_read_file', 'custom_calculation_function_filename');
$forbidden = array(10, 71, 72, 77, 134);

$targets = array(
    79  => 'puzzle',
    86  => 'plaque',
    87  => 'uv_print',
    88  => 'mug',
    89  => 'embossing',
    91  => 'acrylic_prizes',
    92  => 'presswall',
    93  => 'rollup',
    94  => 'pennant',
    95  => 'flag',
    96  => 'print_sheet',
    97  => 'sticker',
    98  => 'laser',
    99  => 'print_roll',
    100 => 'print_offset',
    101 => 'button_pins',
    102 => 'notebook',
    103 => 'canvas',
    105 => 'heat_press',
    106 => 'poly_sticker',
    107 => 'print_sheet',
    108 => 'sticker',
    109 => 'print_offset',
    110 => 'pad_print',
    111 => 'milling',
    112 => 'poly_sticker_pack',
    113 => 'metal_pins',
    114 => 'badge',
    115 => 'calendar',
    116 => 'keychain',
    117 => 'cards',
    118 => 'magnet_acrylic',
    119 => 'magnet_laminated',
    120 => 'tablets',
    121 => 'tablets',
    122 => 'tablets',
    123 => 'badge',
    124 => 'badge',
    125 => 'badge',
    126 => 'badge',
    127 => 'calendar',
    128 => 'calendar',
    129 => 'magnet_laminated',
    130 => 'tablets',
    131 => 'tablets',
);

function ezfc_rf_stop($msg) {
    fwrite(STDERR, "стоп: {$msg}\n");
    exit(1);
}

global $wpdb;
$forms_table = $wpdb->prefix . 'ezfc_forms';
$elements_table = $wpdb->prefix . 'ezfc_forms_elements';

$cmd = isset($args[0]) ? $args[0] : 'show';
if (!in_array($cmd, array('show', 'apply', 'restore'), true)) {
    ezfc_rf_stop("неизвестная команда '{$cmd}': ожидается show | apply | restore <backup.json> [apply]");
}

if ($cmd === 'restore') {
    $backup_file = isset($args[1]) ? $args[1] : '';
    $apply = isset($args[2]) && $args[2] === 'apply';
    if ($backup_file === '' || !is_readable($backup_file)) {
        ezfc_rf_stop("нет читаемого файла бэкапа '{$backup_file}'");
    }
    $backup = json_decode(file_get_contents($backup_file), true);
    if (!is_array($backup) || empty($backup)) {
        ezfc_rf_stop("бэкап '{$backup_file}' не JSON или пуст");
    }

    $plan = array();
    foreach ($backup as $item) {
        if (!is_array($item) || empty($item['id']) || empty($item['f_id'])) {
            ezfc_rf_stop('некорректная запись в бэкапе');
        }
        $el_id = (int) $item['id'];
        $form_id = (int) $item['f_id'];
        if (in_array($form_id, $forbidden, true) || !isset($targets[$form_id])) {
            ezfc_rf_stop("форма {$form_id} запрещена для отката этим скриптом");
        }
        $row = $wpdb->get_row($wpdb->prepare(
            "SELECT id, f_id, data FROM {$elements_table} WHERE id = %d AND f_id = %d",
            $el_id,
            $form_id
        ), ARRAY_A);
        if (!$row) {
            ezfc_rf_stop("элемент {$el_id} формы {$form_id} не найден в БД");
        }
        $data = json_decode($row['data'], true);
        if (!is_array($data) || (isset($data['name']) ? $data['name'] : '') !== 'cjsCalc') {
            ezfc_rf_stop("элемент {$el_id} формы {$form_id} не является cjsCalc");
        }
        $restore_fields = array();
        foreach ($allowed as $key) {
            $restore_fields[$key] = isset($item['old_fields'][$key]) ? (string) $item['old_fields'][$key] : '';
        }
        $plan[] = array(
            'el_id'   => $el_id,
            'form_id' => $form_id,
            'slug'    => $targets[$form_id],
            'data'    => $data,
            'fields'  => $restore_fields,
        );
    }

    echo 'откат ' . count($plan) . ' форм, ' . ($apply ? 'запись' : 'показ, без записи') . "\n";
    foreach ($plan as $entry) {
        foreach ($entry['fields'] as $key => $val) {
            $cur = isset($entry['data'][$key]) ? (string) $entry['data'][$key] : '';
            $mark = $cur === $val ? '=' : '→';
            echo "form {$entry['form_id']} ({$entry['slug']}) el={$entry['el_id']} {$key}: '{$cur}' {$mark} '{$val}'\n";
        }
    }
    if (!$apply) {
        exit(0);
    }
    foreach ($plan as $entry) {
        $merged = array_merge($entry['data'], $entry['fields']);
        $ok = $wpdb->update(
            $elements_table,
            array('data' => wp_json_encode($merged, JSON_UNESCAPED_UNICODE)),
            array('id' => $entry['el_id'], 'f_id' => $entry['form_id'])
        );
        if ($ok === false) {
            ezfc_rf_stop("ошибка записи отката для формы {$entry['form_id']} (el={$entry['el_id']})");
        }
    }
    wp_cache_flush();
    echo "откат завершён; сбросить кэш страниц: wp litespeed-purge all\n";
    exit(0);
}

$apply = ($cmd === 'apply');
$plan = array();

foreach ($targets as $form_id => $slug) {
    if (in_array($form_id, $forbidden, true)) {
        ezfc_rf_stop("форма {$form_id} в списке запрещённых");
    }
    $form_name = $wpdb->get_var($wpdb->prepare("SELECT name FROM {$forms_table} WHERE id = %d", $form_id));
    if ($form_name === null) {
        ezfc_rf_stop("формы {$form_id} ({$slug}) нет в БД");
    }

    $published = $wpdb->get_col($wpdb->prepare(
        "SELECT p.ID FROM {$wpdb->postmeta} m JOIN {$wpdb->posts} p ON p.ID = m.post_id
         WHERE m.meta_key = 'ezfc_form_id' AND m.meta_value = %s AND p.post_status = 'publish'",
        (string) $form_id
    ));
    $shortcode = $wpdb->get_col($wpdb->prepare(
        "SELECT ID FROM {$wpdb->posts} WHERE post_status = 'publish' AND post_content REGEXP %s",
        '\\[ezfc[^]]*id=["\']?' . $form_id . '([^0-9]|$)'
    ));
    if (empty($published) && empty($shortcode)) {
        ezfc_rf_stop("форма {$form_id} ({$slug}) не привязана ни к одной опубликованной странице/товару");
    }

    $el_rows = $wpdb->get_results($wpdb->prepare(
        "SELECT id, f_id, e_id, data FROM {$elements_table} WHERE f_id = %d ORDER BY id",
        $form_id
    ), ARRAY_A);
    $matches = array();
    foreach ($el_rows as $row) {
        $data = json_decode($row['data'], true);
        if (is_array($data) && isset($data['name']) && $data['name'] === 'cjsCalc') {
            $matches[] = array('row' => $row, 'data' => $data);
        }
    }
    if (count($matches) !== 1) {
        ezfc_rf_stop("форма {$form_id} ({$slug}): ожидался ровно 1 элемент cjsCalc, найдено " . count($matches));
    }

    $row = $matches[0]['row'];
    $data = $matches[0]['data'];
    $custom_js = isset($data['custom_calculation']) ? (string) $data['custom_calculation'] : '';
    if (trim($custom_js) === '') {
        ezfc_rf_stop("форма {$form_id} ({$slug}) el={$row['id']}: пустой custom_calculation");
    }

    $rel_path = 'wp-content/plugins/insain-calc-bridge/forms/' . $slug . '.js';
    $abs_path = ABSPATH . $rel_path;
    if (!is_readable($abs_path)) {
        ezfc_rf_stop("форма {$form_id}: нет файла плагина {$abs_path}");
    }
    $file_js = file_get_contents($abs_path);
    if ($file_js === false || strpos($file_js, "insaincalc.calcApi('{$slug}'") === false) {
        ezfc_rf_stop("форма {$form_id}: файл {$rel_path} не содержит insaincalc.calcApi('{$slug}'");
    }

    $fields = array(
        'custom_calculation_function_read_file' => '1',
        'custom_calculation_function_filename'  => '{{abspath}}' . $rel_path,
    );
    $extra = array_diff(array_keys($fields), $allowed);
    if (!empty($extra)) {
        ezfc_rf_stop('ключи вне белого списка: ' . implode(',', $extra));
    }

    $old_fields = array();
    foreach ($allowed as $key) {
        $old_fields[$key] = isset($data[$key]) ? (string) $data[$key] : '';
    }

    $plan[] = array(
        'form_id'    => $form_id,
        'form_name'  => $form_name,
        'slug'       => $slug,
        'el_id'      => (int) $row['id'],
        'data'       => $data,
        'old_fields' => $old_fields,
        'fields'     => $fields,
        'js_len'     => strlen($custom_js),
    );
}

echo 'форм в плане: ' . count($plan) . ', режим: ' . ($apply ? 'ЗАПИСЬ' : 'показ (dry-run)') . "\n";
foreach ($plan as $entry) {
    $rf_old = $entry['old_fields']['custom_calculation_function_read_file'];
    $fn_old = $entry['old_fields']['custom_calculation_function_filename'];
    $rf_new = $entry['fields']['custom_calculation_function_read_file'];
    $fn_new = $entry['fields']['custom_calculation_function_filename'];
    echo "form {$entry['form_id']} ({$entry['slug']}) «{$entry['form_name']}» el={$entry['el_id']} (custom_calculation={$entry['js_len']} B): "
        . "read_file '{$rf_old}'→'{$rf_new}', filename '{$fn_old}'→'{$fn_new}'\n";
}

if (!$apply) {
    exit(0);
}

$backup_file = '/tmp/ezfc-read-file-' . gmdate('Ymd-His') . '.json';
$backup_data = array();
foreach ($plan as $entry) {
    $backup_data[] = array(
        'id'         => $entry['el_id'],
        'f_id'       => $entry['form_id'],
        'slug'       => $entry['slug'],
        'old_fields' => $entry['old_fields'],
    );
}
if (file_put_contents($backup_file, wp_json_encode($backup_data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)) === false) {
    ezfc_rf_stop("не удалось записать бэкап {$backup_file}");
}
echo "бэкап: {$backup_file}\n";

foreach ($plan as $entry) {
    $merged = array_merge($entry['data'], $entry['fields']);
    $ok = $wpdb->update(
        $elements_table,
        array('data' => wp_json_encode($merged, JSON_UNESCAPED_UNICODE)),
        array('id' => $entry['el_id'], 'f_id' => $entry['form_id'])
    );
    if ($ok === false) {
        ezfc_rf_stop("ошибка записи формы {$entry['form_id']} (el={$entry['el_id']}); откат из {$backup_file}");
    }
}

wp_cache_flush();
echo 'записано форм: ' . count($plan) . "; сбросить кэш страниц: wp litespeed-purge all\n";
