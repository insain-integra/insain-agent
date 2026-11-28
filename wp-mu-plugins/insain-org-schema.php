<?php
/**
 * Plugin Name: Insain Organization Schema
 * Description: Дописывает Organization и LocalBusiness в граф Yoast. Контакты городов читаются из записей region WT Geotargeting по городу страницы. Эталон значений — docs/site/facts.md.
 */

if (!defined('ABSPATH')) {
    exit;
}

/**
 * Slug страницы под «Контакты» → название записи region и юрлицо.
 * Телефонов, почт и адресов здесь нет: их отдаёт мета region.
 * Эталон — docs/site/facts.md.
 *
 * @return array<string, array{region: string, legalName: string, taxID: string}>
 */
function insain_org_schema_cities(): array
{
    return array(
        'ekaterinburg' => array(
            'region' => 'Екатеринбург',
            'legalName' => 'ООО «ИНСАЙН-ПРИНТ»',
            'taxID' => '6671350438',
        ),
        'snezhinsk' => array(
            'region' => 'Снежинск',
            'legalName' => 'ООО «ИНСАЙН»',
            'taxID' => '7423023065',
        ),
        'chelyabinsk' => array(
            'region' => 'Челябинск',
            'legalName' => 'ООО «ИНСАЙН»',
            'taxID' => '7423023065',
        ),
        'perm' => array(
            'region' => 'Пермь',
            'legalName' => 'ООО «ИНСАЙН»',
            'taxID' => '7423023065',
        ),
        'tyumen' => array(
            'region' => 'Тюмень',
            'legalName' => 'ООО «ИНСАЙН»',
            'taxID' => '7423023065',
        ),
    );
}

/**
 * Город текущей страницы или null, если это не /contacts/<город>/.
 *
 * @return array{region: string, legalName: string, taxID: string}|null
 */
function insain_org_schema_current_city(): ?array
{
    if (!function_exists('is_page') || !is_page()) {
        return null;
    }
    $page = get_queried_object();
    if (!$page instanceof WP_Post || $page->post_type !== 'page') {
        return null;
    }
    $parent = $page->post_parent ? get_post($page->post_parent) : null;
    if (!$parent instanceof WP_Post || $parent->post_name !== 'contacts') {
        return null;
    }
    $cities = insain_org_schema_cities();

    return $cities[$page->post_name] ?? null;
}

/**
 * Запись region по точному названию. Геолокация посетителя не участвует:
 * suppress_filters отсекает выбор города плагином WT.
 */
function insain_org_schema_region_by_title(string $title): ?WP_Post
{
    static $cache = array();
    if (array_key_exists($title, $cache)) {
        return $cache[$title];
    }
    $cache[$title] = null;
    if ($title === '' || !class_exists('WP_Query')) {
        return null;
    }
    $query = new WP_Query(array(
        'post_type' => 'region',
        'post_status' => 'publish',
        'posts_per_page' => 1,
        'title' => $title,
        'orderby' => 'ID',
        'order' => 'ASC',
        'suppress_filters' => true,
        'no_found_rows' => true,
        'ignore_sticky_posts' => true,
    ));
    $post = $query->posts[0] ?? null;
    if ($post instanceof WP_Post && $post->post_title === $title) {
        $cache[$title] = $post;
    }

    return $cache[$title];
}

/**
 * Регион с by_default (Екатеринбург). Значение меты в WT бывает 1 или true.
 */
function insain_org_schema_default_region(): ?WP_Post
{
    static $cached = false;
    static $post = null;
    if ($cached) {
        return $post;
    }
    $cached = true;
    if (!class_exists('WP_Query')) {
        return null;
    }
    $query = new WP_Query(array(
        'post_type' => 'region',
        'post_status' => 'publish',
        'posts_per_page' => 1,
        'orderby' => 'ID',
        'order' => 'ASC',
        'suppress_filters' => true,
        'no_found_rows' => true,
        'ignore_sticky_posts' => true,
        'meta_query' => array(
            array(
                'key' => 'by_default',
                'value' => array('1', 'true', 'on', 'yes'),
                'compare' => 'IN',
            ),
        ),
    ));
    $found = $query->posts[0] ?? null;
    $post = $found instanceof WP_Post ? $found : null;

    return $post;
}

/**
 * Текст мета-поля. Пусто, массив и объект — пустая строка, без предупреждений.
 * Ведущий апостроф у телефона WT снимается.
 */
function insain_org_schema_meta_text(int $post_id, string $key): string
{
    if ($post_id <= 0 || !function_exists('get_post_meta')) {
        return '';
    }
    $value = get_post_meta($post_id, $key, true);
    if (!is_scalar($value)) {
        return '';
    }
    $text = trim((string) $value);
    if ($text !== '' && $text[0] === "'") {
        $text = trim(substr($text, 1));
    }

    return $text;
}

/**
 * Индекс: address_postal_code — «Почтовый индекс» на вкладке «Контакты»
 * (wt_geotargeting_pro/modules/wt_contacts/wt_contacts_admin.php).
 * Если поле пустое — postal_code («Почтовый индекс региона»). Пустое наружу не отдаём.
 */
function insain_org_schema_postal(int $post_id): string
{
    $postal = insain_org_schema_meta_text($post_id, 'address_postal_code');
    if ($postal === '') {
        $postal = insain_org_schema_meta_text($post_id, 'postal_code');
    }

    return $postal;
}

/**
 * @return list<string>
 */
function insain_org_schema_phones(string $raw): array
{
    if ($raw === '') {
        return array();
    }
    $parts = preg_split('/\s*,\s*/u', $raw);
    if (!is_array($parts)) {
        return array();
    }
    $phones = array();
    foreach ($parts as $part) {
        $part = trim((string) $part);
        if ($part !== '' && $part[0] === "'") {
            $part = trim(substr($part, 1));
        }
        if ($part !== '') {
            $phones[] = $part;
        }
    }

    return $phones;
}

/**
 * Один номер — строка, несколько — массив. Пусто — null.
 *
 * @param list<string> $phones
 * @return string|list<string>|null
 */
function insain_org_schema_telephone(array $phones)
{
    if (count($phones) === 1) {
        return $phones[0];
    }
    if (count($phones) > 1) {
        return array_values($phones);
    }

    return null;
}

/**
 * @return list<string>
 */
function insain_org_schema_parse_days(string $raw): array
{
    $order = array('пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс');
    $map = array(
        'пн' => 'https://schema.org/Monday',
        'вт' => 'https://schema.org/Tuesday',
        'ср' => 'https://schema.org/Wednesday',
        'чт' => 'https://schema.org/Thursday',
        'пт' => 'https://schema.org/Friday',
        'сб' => 'https://schema.org/Saturday',
        'вс' => 'https://schema.org/Sunday',
    );
    $text = function_exists('mb_strtolower') ? mb_strtolower($raw) : strtolower($raw);
    $text = str_replace(array('—', '–', '−', '.'), array('-', '-', '-', ''), $text);
    $parts = preg_split('/\s*,\s*/u', $text);
    if (!is_array($parts)) {
        return array();
    }
    $days = array();
    foreach ($parts as $part) {
        $part = trim($part);
        if ($part === '') {
            continue;
        }
        if (preg_match('/^(пн|вт|ср|чт|пт|сб|вс)\s*-\s*(пн|вт|ср|чт|пт|сб|вс)$/u', $part, $match)) {
            $from = array_search($match[1], $order, true);
            $to = array_search($match[2], $order, true);
            if ($from === false || $to === false || $to < $from) {
                return array();
            }
            for ($i = $from; $i <= $to; $i++) {
                $days[] = $map[$order[$i]];
            }
            continue;
        }
        if (!isset($map[$part])) {
            return array();
        }
        $days[] = $map[$part];
    }

    return array_values(array_unique($days));
}

/**
 * @return array{0: string, 1: string}|null opens, closes в HH:MM
 */
function insain_org_schema_parse_time(string $raw): ?array
{
    $text = str_replace(array('—', '–', '−'), '-', $raw);
    if (!preg_match('/(\d{1,2})[:.](\d{2})\s*(?:-|до)\s*(\d{1,2})[:.](\d{2})/u', $text, $match)) {
        return null;
    }
    $open_h = (int) $match[1];
    $open_m = (int) $match[2];
    $close_h = (int) $match[3];
    $close_m = (int) $match[4];
    if ($open_h > 23 || $close_h > 23 || $open_m > 59 || $close_m > 59) {
        return null;
    }
    $opens = sprintf('%02d:%02d', $open_h, $open_m);
    $closes = sprintf('%02d:%02d', $close_h, $close_m);
    if ($opens >= $closes) {
        return null;
    }

    return array($opens, $closes);
}

/**
 * Пустые или неразобранные дни/время — null, свойство в схему не попадает.
 *
 * @return array<string, mixed>|null
 */
function insain_org_schema_opening_hours(int $post_id): ?array
{
    $days_raw = insain_org_schema_meta_text($post_id, 'working_hours_days');
    $time_raw = insain_org_schema_meta_text($post_id, 'working_hours_time');
    if ($days_raw === '' || $time_raw === '') {
        return null;
    }
    $days = insain_org_schema_parse_days($days_raw);
    $range = insain_org_schema_parse_time($time_raw);
    if ($days === array() || $range === null) {
        return null;
    }

    return array(
        '@type' => 'OpeningHoursSpecification',
        'dayOfWeek' => $days,
        'opens' => $range[0],
        'closes' => $range[1],
    );
}

/**
 * @id узла Organization в уже собранном графе Yoast.
 * Если узла нет — канонический вид <site>/#organization.
 */
function insain_org_schema_organization_id(array $graph, $context): string
{
    foreach ($graph as $node) {
        if (!is_array($node)) {
            continue;
        }
        $type = $node['@type'] ?? '';
        $types = is_array($type) ? $type : array($type);
        $is_org = in_array('Organization', $types, true);
        $is_local = in_array('LocalBusiness', $types, true);
        $id = $node['@id'] ?? '';
        if ($is_org && !$is_local && is_string($id) && $id !== '') {
            return $id;
        }
    }
    $site = '';
    if (is_object($context) && isset($context->site_url) && is_string($context->site_url)) {
        $site = $context->site_url;
    }
    if ($site === '' && function_exists('home_url')) {
        $site = (string) home_url('/');
    }
    if ($site === '') {
        return '';
    }

    return untrailingslashit($site) . '/#organization';
}

/**
 * @return array<string, mixed>|null
 */
function insain_org_schema_contact_point(): ?array
{
    $region = insain_org_schema_default_region();
    if (!$region instanceof WP_Post) {
        return null;
    }
    $telephone = insain_org_schema_telephone(
        insain_org_schema_phones(insain_org_schema_meta_text($region->ID, 'phone'))
    );
    $email = insain_org_schema_meta_text($region->ID, 'email');
    if ($telephone === null && $email === '') {
        return null;
    }
    $point = array(
        '@type' => 'ContactPoint',
        'contactType' => 'customer service',
    );
    if ($telephone !== null) {
        $point['telephone'] = $telephone;
    }
    if ($email !== '') {
        $point['email'] = $email;
    }

    return $point;
}

/**
 * @param mixed $data
 * @return mixed
 */
function insain_org_schema_filter_organization($data, $context = null)
{
    unset($context);
    if (!is_array($data)) {
        return $data;
    }
    $data['foundingDate'] = '2008';
    $areas = array();
    foreach (insain_org_schema_cities() as $city) {
        $areas[] = array(
            '@type' => 'City',
            'name' => $city['region'],
        );
    }
    $data['areaServed'] = $areas;
    $point = insain_org_schema_contact_point();
    if ($point !== null) {
        $data['contactPoint'] = $point;
    }

    return $data;
}

/**
 * @return array<string, mixed>|null
 */
function insain_org_schema_local_business(string $organization_id): ?array
{
    $city = insain_org_schema_current_city();
    if ($city === null) {
        return null;
    }
    $region = insain_org_schema_region_by_title($city['region']);
    if (!$region instanceof WP_Post) {
        return null;
    }
    $page = function_exists('get_queried_object') ? get_queried_object() : null;
    $url = ($page instanceof WP_Post && function_exists('get_permalink')) ? get_permalink($page) : '';
    if (!is_string($url) || $url === '') {
        return null;
    }
    $url = trailingslashit($url);

    $address = array(
        '@type' => 'PostalAddress',
        'addressLocality' => $region->post_title,
        'addressCountry' => 'RU',
    );
    $street = insain_org_schema_meta_text($region->ID, 'address');
    if ($street !== '') {
        $address['streetAddress'] = $street;
    }
    $postal = insain_org_schema_postal($region->ID);
    if ($postal !== '') {
        $address['postalCode'] = $postal;
    }

    $piece = array(
        '@type' => 'LocalBusiness',
        '@id' => $url . '#localbusiness',
        'name' => 'Инсайн',
        'legalName' => $city['legalName'],
        'taxID' => $city['taxID'],
        'address' => $address,
        'url' => $url,
    );
    $telephone = insain_org_schema_telephone(
        insain_org_schema_phones(insain_org_schema_meta_text($region->ID, 'phone'))
    );
    if ($telephone !== null) {
        $piece['telephone'] = $telephone;
    }
    $email = insain_org_schema_meta_text($region->ID, 'email');
    if ($email !== '') {
        $piece['email'] = $email;
    }
    $hours = insain_org_schema_opening_hours($region->ID);
    if ($hours !== null) {
        $piece['openingHoursSpecification'] = $hours;
    }
    if ($organization_id !== '') {
        $piece['parentOrganization'] = array('@id' => $organization_id);
    }

    return $piece;
}

/**
 * Приоритет 20: insain-geo-yoast-fix.php тоже фильтрует wpseo_schema_graph
 * и к этому моменту уже убирает маски {region_*. Мы только дописываем узел.
 *
 * @param mixed $graph
 * @return mixed
 */
function insain_org_schema_filter_graph($graph, $context = null)
{
    if (!is_array($graph)) {
        return $graph;
    }
    $piece = insain_org_schema_local_business(insain_org_schema_organization_id($graph, $context));
    if ($piece === null) {
        return $graph;
    }
    foreach ($graph as $node) {
        if (is_array($node) && isset($node['@id']) && $node['@id'] === $piece['@id']) {
            return $graph;
        }
    }
    $graph[] = $piece;

    return $graph;
}

add_filter('wpseo_schema_organization', 'insain_org_schema_filter_organization', 10, 2);
add_filter('wpseo_schema_graph', 'insain_org_schema_filter_graph', 20, 2);
