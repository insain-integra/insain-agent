// Форма 87 CalcUVPrint, элемент cjsCalc (3356). Id полей — боевой формы 87.
var qty = {{numN}};
var width = {{numW}};
var height = {{numH}};
var itemWidth = {{numItemW}};
var itemHeight = {{numItemH}};
var color = ezfc_functions.get_value_from(3342, true)[0];
var colorIndex = ezfc_functions.get_value_from(3342, true, false, { return_value: 'index' })[0];
var resolution = Number(ezfc_functions.get_value_from(3345, true)[0]) || 0;
var resolutionIndex = ezfc_functions.get_value_from(3345, true, false, { return_value: 'index' })[0];
var surfaceRaw = ezfc_functions.get_value_from(3346, true)[0];
var surfaceIndex = ezfc_functions.get_value_from(3346, true, false, { return_value: 'index' })[0];
var materialIndex = ezfc_functions.get_value_from(3349, true, false, { return_value: 'index' })[0];
var presetRaw = ezfc_functions.get_value_from(3341, true)[0];
var presetIndex = ezfc_functions.get_value_from(3341, true, false, { return_value: 'index' })[0];
var modeRaw = ezfc_functions.get_value_from(3369, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;
// Чекбокс: get_value_from → [true]/0/'true'; без [0], как в старом calcUVPrint cjsCalc
var isNumber = ezfc_functions.get_value_from(3351, true) == 'true';
var isBarcode = ezfc_functions.get_value_from(3352, true) == 'true';
var isVariables = ezfc_functions.get_value_from(3354, true) == 'true';
var isCustomerMaterial = ezfc_functions.get_value_from(3353, true) == 'true';

var presetParts = String(presetRaw == null ? '0' : presetRaw).split(',');
if (presetRaw && String(presetRaw) !== '0' && presetParts.length >= 5) {
    width = parseInt(presetParts[0], 10);
    height = parseInt(presetParts[1], 10);
    itemWidth = parseInt(presetParts[2], 10);
    itemHeight = parseInt(presetParts[3], 10);
    resolution = Number(presetParts[4]) || 0;
    surfaceRaw = 'isPlain';
}

var surface = (surfaceRaw === 'isAround' || surfaceRaw === 'round') ? 'round' : 'plain';

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    numItemW: itemWidth,
    numItemH: itemHeight,
    dpdColor: colorIndex,
    dpdResolution: resolutionIndex,
    dpdSurfacePrint: surfaceIndex,
    dpdSurfaceMaterial: materialIndex,
    dpdPreset: presetIndex,
    rdoModeProduction: mode,
    ckbNumber: isNumber ? 1 : 0,
    ckbBarcode: isBarcode ? 1 : 0,
    ckbVariables: isVariables ? 1 : 0,
    ckbMaterialCustomer: isCustomerMaterial ? 1 : 0
});

insaincalc.calcApi('uv_print', {
    quantity: Number(qty) || 1,
    width: Number(width) || 1,
    height: Number(height) || 1,
    item_width: Number(itemWidth) || Number(width) || 1,
    item_height: Number(itemHeight) || Number(height) || 1,
    resolution: resolution,
    color: color,
    surface: surface,
    mode: mode,
    is_number: isNumber,
    is_barcode: isBarcode,
    is_variables: isVariables,
    is_customer_material: isCustomerMaterial
}).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
