// Форма CalcAcrylicMedals (acrylic_medals), элемент cjsCalc (read_file).
// Имена элементов разрешаются через get_element_id_by_name(__form_id__, ...), без числовых id.
function first(v) {
    return Array.isArray(v) ? v[0] : v;
}

function optionIndex(v) {
    if (v == null || typeof v !== 'object' || v[0] == null || v[0] === '') {
        return '';
    }
    return v[0];
}

var qty = {{numN}};

var shapeEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdShape');
var shapeVal = first(ezfc_functions.get_value_from(shapeEl, true));
var shapeIdx = optionIndex(ezfc_functions.get_value_from(shapeEl, true, false, { return_value: 'index' }));

var shape = 'circle';
var widthMm = 70;
var heightMm = 70;
if (shapeVal === 'custom') {
    shape = 'custom';
    widthMm = Number({{numWidth}}) || 70;
    heightMm = Number({{numHeight}}) || 70;
} else {
    var mCircle = /^circle(\d+)$/.exec(String(shapeVal || ''));
    var diameter = mCircle ? Number(mCircle[1]) : 70;
    widthMm = diameter;
    heightMm = diameter;
}

var materialEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdMaterial');
var materialId = first(ezfc_functions.get_value_from(materialEl, true)) || 'AcrylTrans3';
var materialIdx = optionIndex(ezfc_functions.get_value_from(materialEl, true, false, { return_value: 'index' }));

var decorEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdDecor');
var decor = first(ezfc_functions.get_value_from(decorEl, true)) || 'uv_front';
var decorIdx = optionIndex(ezfc_functions.get_value_from(decorEl, true, false, { return_value: 'index' }));

var twoLayersEl = ezfc_functions.get_element_id_by_name(__form_id__, 'ckbTwoLayers');
var twoLayersVal = first(ezfc_functions.get_value_from(twoLayersEl, true));
var twoLayers = twoLayersVal === '1' || twoLayersVal === 1 || twoLayersVal === 'true' || twoLayersVal === true;

var materialTopEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdMaterialTop');
var topMaterialId = first(ezfc_functions.get_value_from(materialTopEl, true)) || 'AcrylWhite3';
var materialTopIdx = optionIndex(ezfc_functions.get_value_from(materialTopEl, true, false, { return_value: 'index' }));

var topDecorEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdTopDecor');
var topDecor = first(ezfc_functions.get_value_from(topDecorEl, true)) || 'uv_front';
var topDecorIdx = optionIndex(ezfc_functions.get_value_from(topDecorEl, true, false, { return_value: 'index' }));

var topWidthMm = Number({{numTopWidth}}) || 50;
var topHeightMm = Number({{numTopHeight}}) || 50;

var ribbonTypeEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdRibbonType');
var ribbonType = first(ezfc_functions.get_value_from(ribbonTypeEl, true)) || 'universal';
var ribbonTypeIdx = optionIndex(ezfc_functions.get_value_from(ribbonTypeEl, true, false, { return_value: 'index' }));

var ribbonUnivEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdRibbon');
var ribbonUnivId = first(ezfc_functions.get_value_from(ribbonUnivEl, true)) || 'RibbonV2WBLR';
var ribbonUnivIdx = optionIndex(ezfc_functions.get_value_from(ribbonUnivEl, true, false, { return_value: 'index' }));

var ribbonPrintEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdRibbonPrint');
var ribbonPrintId = first(ezfc_functions.get_value_from(ribbonPrintEl, true)) || 'RibbonPrintSatin25_40';
var ribbonPrintIdx = optionIndex(ezfc_functions.get_value_from(ribbonPrintEl, true, false, { return_value: 'index' }));

// 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeEl = ezfc_functions.get_element_id_by_name(__form_id__, 'rdoModeProduction');
var modeRaw = ezfc_functions.get_value_from(modeEl, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    dpdShape: shapeIdx,
    numWidth: shape === 'custom' ? widthMm : '',
    numHeight: shape === 'custom' ? heightMm : '',
    dpdMaterial: materialIdx,
    dpdDecor: decorIdx,
    ckbTwoLayers: twoLayers ? '1' : '',
    dpdMaterialTop: twoLayers ? materialTopIdx : '',
    dpdTopDecor: twoLayers ? topDecorIdx : '',
    numTopWidth: twoLayers ? topWidthMm : '',
    numTopHeight: twoLayers ? topHeightMm : '',
    dpdRibbonType: ribbonTypeIdx,
    dpdRibbon: ribbonType === 'universal' ? ribbonUnivIdx : '',
    dpdRibbonPrint: ribbonType === 'print' ? ribbonPrintIdx : '',
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    shape: shape,
    width_mm: widthMm,
    height_mm: heightMm,
    material_id: materialId,
    decor: decor,
    two_layers: twoLayers,
    mode: mode
};

if (twoLayers) {
    params.top_material_id = topMaterialId;
    params.top_decor = topDecor;
    params.top_width_mm = topWidthMm;
    params.top_height_mm = topHeightMm;
}

if (ribbonType === 'universal') {
    params.ribbon_id = ribbonUnivId;
} else if (ribbonType === 'print') {
    params.ribbon_id = ribbonPrintId;
}

insaincalc.calcApi('acrylic_medals', params).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
