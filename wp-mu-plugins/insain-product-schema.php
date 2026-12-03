<?php
/**
 * Plugin Name: Insain Product Schema
 * Description: Для товаров SKU INS… отключает штатный JSON-LD Product WooCommerce и добавляет Product + Offer/AggregateOffer в граф Yoast по мета-полю _insain_price_from.
 */

if (!defined('ABSPATH')) {
    exit;
}

/**
 * Проверка, что SKU относится к собственной продукции Инсайн (INS…).
 */
function insain_product_schema_is_ins_sku($sku): bool
{
    if (!is_string($sku)) {
        return false;
    }

    return preg_match('/^INS/i', trim($sku)) === 1;
}

/**
 * Разобрать положительную цену из мета-поля; при некорректном/пустом значении — null.
 *
 * @param mixed $raw
 */
function insain_product_schema_parse_price($raw): ?string
{
    if (!is_scalar($raw)) {
        return null;
    }
    $clean = preg_replace('/\s+/u', '', (string) $raw);
    if (!is_string($clean) || $clean === '') {
        return null;
    }
    $clean = str_replace(',', '.', $clean);
    if (preg_match('/^\d+(?:\.\d+)?$/', $clean) !== 1) {
        return null;
    }
    $val = (float) $clean;
    if (!is_finite($val) || $val <= 0.0) {
        return null;
    }

    return rtrim(rtrim(sprintf('%.2F', $val), '0'), '.');
}

/**
 * Текущий просматриваемый товар с SKU INS… или null.
 */
function insain_product_schema_current_post(): ?WP_Post
{
    $is_single_product = (function_exists('is_singular') && is_singular('product'))
        || (function_exists('is_product') && is_product());
    if (!$is_single_product || !function_exists('get_queried_object') || !function_exists('get_post_meta')) {
        return null;
    }
    $post = get_queried_object();
    if (!$post instanceof WP_Post || $post->post_type !== 'product') {
        return null;
    }
    $sku = (string) get_post_meta($post->ID, '_sku', true);
    if (!insain_product_schema_is_ins_sku($sku)) {
        return null;
    }

    return $post;
}

/**
 * Отключает отдельный блок Product WooCommerce для товаров SKU INS…
 * (чтобы не выводить заглушку _price=1 / InStock / seller без @id и не дублировать Product).
 * Остальные товары (каталог поставщиков) не затрагиваются.
 *
 * @param mixed $markup
 * @param mixed $product
 * @return mixed
 */
function insain_product_schema_filter_wc_product($markup, $product = null)
{
    $sku = '';
    $product_id = 0;
    if (is_object($product)) {
        if (method_exists($product, 'get_sku')) {
            $sku = (string) $product->get_sku();
        }
        if (method_exists($product, 'get_id')) {
            $product_id = (int) $product->get_id();
        }
    }
    if ($sku === '' && $product_id > 0 && function_exists('get_post_meta')) {
        $sku = (string) get_post_meta($product_id, '_sku', true);
    }
    if (insain_product_schema_is_ins_sku($sku)) {
        return array();
    }

    return $markup;
}

/**
 * Проверяет, содержит ли @type узла указанный тип.
 *
 * @param array<string, mixed> $node
 */
function insain_product_schema_has_type(array $node, string $expected): bool
{
    $type = $node['@type'] ?? '';
    $types = is_array($type) ? $type : array($type);

    return in_array($expected, $types, true);
}

/**
 * @id узла Organization в графе Yoast (или канонический вид <site>/#organization).
 *
 * @param array<int, mixed> $graph
 * @param mixed $context
 */
function insain_product_schema_organization_id(array $graph, $context): string
{
    foreach ($graph as $node) {
        if (!is_array($node)) {
            continue;
        }
        $is_org = insain_product_schema_has_type($node, 'Organization');
        $is_local = insain_product_schema_has_type($node, 'LocalBusiness');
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
 * Индекс узла WebPage в графе Yoast.
 *
 * @param array<int, mixed> $graph
 */
function insain_product_schema_webpage_index(array $graph): ?int
{
    foreach ($graph as $idx => $node) {
        if (is_array($node) && insain_product_schema_has_type($node, 'WebPage')) {
            return (int) $idx;
        }
    }

    return null;
}

/**
 * Ссылка на изображение товара: #primaryimage из графа Yoast или URL миниатюры.
 *
 * @param array<int, mixed> $graph
 * @return array<string, string>|string|null
 */
function insain_product_schema_image(array $graph, int $post_id)
{
    foreach ($graph as $node) {
        if (!is_array($node)) {
            continue;
        }
        if (insain_product_schema_has_type($node, 'WebPage')) {
            $primary = $node['primaryImageOfPage'] ?? null;
            if (is_array($primary) && !empty($primary['@id']) && is_string($primary['@id'])) {
                return array('@id' => $primary['@id']);
            }
        }
        $id = $node['@id'] ?? '';
        if (is_string($id) && substr($id, -13) === '#primaryimage') {
            return array('@id' => $id);
        }
    }
    if ($post_id > 0 && function_exists('get_post_thumbnail_id') && function_exists('wp_get_attachment_image_url')) {
        $thumb_id = (int) get_post_thumbnail_id($post_id);
        if ($thumb_id > 0) {
            $img_url = wp_get_attachment_image_url($thumb_id, 'full');
            if (is_string($img_url) && $img_url !== '') {
                return $img_url;
            }
        }
    }

    return null;
}

/**
 * Короткое текстовое описание для Product.description без HTML и шорткодов.
 *
 * @param array<int, mixed> $graph
 */
function insain_product_schema_description(array $graph, WP_Post $post): string
{
    $wp_idx = insain_product_schema_webpage_index($graph);
    if ($wp_idx !== null && isset($graph[$wp_idx]['description']) && is_string($graph[$wp_idx]['description'])) {
        $desc = trim($graph[$wp_idx]['description']);
        if ($desc !== '' && strpos($desc, '{region_') === false) {
            return $desc;
        }
    }

    $candidates = array((string) $post->post_excerpt, (string) $post->post_content);
    foreach ($candidates as $raw) {
        if ($raw === '') {
            continue;
        }
        $text = function_exists('strip_shortcodes') ? strip_shortcodes($raw) : $raw;
        $text = preg_replace('/\[[^\]]+\]/', ' ', $text);
        $text = function_exists('wp_strip_all_tags') ? wp_strip_all_tags((string) $text, true) : strip_tags((string) $text);
        $text = html_entity_decode((string) $text, ENT_QUOTES | ENT_HTML5, 'UTF-8');
        $text = preg_replace('/\s+/u', ' ', trim((string) $text));
        if (!is_string($text) || $text === '' || strpos($text, '{region_') !== false) {
            continue;
        }
        if (function_exists('mb_strlen') && mb_strlen($text, 'UTF-8') > 400) {
            $text = rtrim(mb_substr($text, 0, 397, 'UTF-8')) . '…';
        }

        return $text;
    }

    return '';
}

/**
 * Собрать узел Product для карточки INS… или null, если ориентир цены (_insain_price_from) не задан.
 * Без _insain_price_from узел Product не выводится, чтобы не отдавать невалидный Product без offers.
 *
 * @param array<int, mixed> $graph
 * @param mixed $context
 * @return array<string, mixed>|null
 */
function insain_product_schema_build_node(WP_Post $post, array $graph, $context): ?array
{
    $price_from = insain_product_schema_parse_price(get_post_meta($post->ID, '_insain_price_from', true));
    if ($price_from === null) {
        return null;
    }

    $url = function_exists('get_permalink') ? get_permalink($post) : '';
    if (!is_string($url) || $url === '') {
        return null;
    }
    $url = trailingslashit($url);
    $product_id = $url . '#product';
    $sku = trim((string) get_post_meta($post->ID, '_sku', true));

    $raw_title = function_exists('get_the_title') ? get_the_title($post) : $post->post_title;
    $name = trim(function_exists('wp_strip_all_tags') ? wp_strip_all_tags((string) $raw_title) : strip_tags((string) $raw_title));
    if ($name === '') {
        return null;
    }

    $wp_idx = insain_product_schema_webpage_index($graph);
    $webpage_id = $url;
    if ($wp_idx !== null && isset($graph[$wp_idx]['@id']) && is_string($graph[$wp_idx]['@id']) && $graph[$wp_idx]['@id'] !== '') {
        $webpage_id = $graph[$wp_idx]['@id'];
    }

    $org_id = insain_product_schema_organization_id($graph, $context);
    $price_to = insain_product_schema_parse_price(get_post_meta($post->ID, '_insain_price_to', true));

    if ($price_to !== null && (float) $price_to > (float) $price_from) {
        $has_calc = trim((string) get_post_meta($post->ID, 'ezfc_form_id', true)) !== '';
        $offer = array(
            '@type' => 'AggregateOffer',
            'lowPrice' => $price_from,
            'highPrice' => $price_to,
            'priceCurrency' => 'RUB',
            'availability' => 'https://schema.org/PreOrder',
            'url' => $url,
            'description' => $has_calc
                ? 'Цена за 1 шт. зависит от тиража и параметров; точный расчёт доступен в онлайн-калькуляторе на странице.'
                : 'Цена зависит от тиража и параметров изготовления.',
        );
        $offer_count = (int) get_post_meta($post->ID, '_insain_offer_count', true);
        if ($offer_count > 0) {
            $offer['offerCount'] = $offer_count;
        }
    } else {
        $offer = array(
            '@type' => 'Offer',
            'price' => $price_from,
            'priceCurrency' => 'RUB',
            'availability' => 'https://schema.org/PreOrder',
            'url' => $url,
        );
    }
    if ($org_id !== '') {
        $offer['seller'] = array('@id' => $org_id);
    }

    $node = array(
        '@type' => 'Product',
        '@id' => $product_id,
        'name' => $name,
        'url' => $url,
        'mainEntityOfPage' => array('@id' => $webpage_id),
        'sku' => $sku,
        'brand' => array(
            '@type' => 'Brand',
            'name' => 'Инсайн',
        ),
        'offers' => $offer,
    );

    $image = insain_product_schema_image($graph, (int) $post->ID);
    if ($image !== null) {
        $node['image'] = $image;
    }

    $description = insain_product_schema_description($graph, $post);
    if ($description !== '') {
        $node['description'] = $description;
    }

    return $node;
}

/**
 * Приоритет 25: после insain-geo-yoast-fix.php и insain-org-schema.php (20).
 *
 * @param mixed $graph
 * @param mixed $context
 * @return mixed
 */
function insain_product_schema_filter_graph($graph, $context = null)
{
    if (!is_array($graph)) {
        return $graph;
    }
    $post = insain_product_schema_current_post();
    if ($post === null) {
        return $graph;
    }
    $piece = insain_product_schema_build_node($post, $graph, $context);
    if ($piece === null) {
        return $graph;
    }
    foreach ($graph as $node) {
        if (is_array($node) && isset($node['@id']) && $node['@id'] === $piece['@id']) {
            return $graph;
        }
    }
    $wp_idx = insain_product_schema_webpage_index($graph);
    if ($wp_idx !== null && is_array($graph[$wp_idx]) && !isset($graph[$wp_idx]['mainEntity'])) {
        $graph[$wp_idx]['mainEntity'] = array('@id' => $piece['@id']);
    }
    $graph[] = $piece;

    return $graph;
}

add_filter('woocommerce_structured_data_product', 'insain_product_schema_filter_wc_product', 10, 2);
add_filter('wpseo_schema_graph', 'insain_product_schema_filter_graph', 25, 2);
