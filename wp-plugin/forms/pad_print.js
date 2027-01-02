// Форма 110 CalcPadPrint, элемент cjsCalc (4039). Id полей — боевой формы 110.
var qty = {{numN}};
var sizeItem = ezfc_functions.get_value_from(4031, true)[0] || 'isSmallItems';
var presetIndex = ezfc_functions.get_value_from(4031, true, false, { return_value: 'index' })[0];
var colorRaw = ezfc_functions.get_value_from(4032, true)[0];
var color = Number(colorRaw) || 1;
var colorIndex = ezfc_functions.get_value_from(4032, true, false, { return_value: 'index' })[0];
// Материал поверхности не используется в calcPadPrint.js и API, сохраняется только в URL.
var surfaceIndex = ezfc_functions.get_value_from(4033, true, false, { return_value: 'index' })[0];

// Чекбокс: get_value_from → [true]/0/'true'; без [0], как в старом CalcPadPrint cjsCalc.
var isPantone = ezfc_functions.get_value_from(4035, true) == 'true';
var isMaterialCustomer = ezfc_functions.get_value_from(4036, true) == 'true';
var isPacking = ezfc_functions.get_value_from(4037, true) == 'true';

// 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(4053, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    dpdPreset: presetIndex,
    dpdColor: colorIndex,
    dpdSurfaceMaterial: surfaceIndex,
    // Чекбокс: GET_check=index; включён → индекс единственной опции 0; выключен → '' (удалить).
    ckbPantone: isPantone ? 0 : '',
    ckbMaterialCustomer: isMaterialCustomer ? 0 : '',
    ckbPacking: isPacking ? 0 : '',
    rdoModeProduction: mode
});

insaincalc.calcApi('pad_print', {
    quantity: Number(qty) || 1,
    size_item: sizeItem,
    color: color,
    is_pantone: isPantone,
    is_packing: isPacking,
    material_mode: isMaterialCustomer ? 'isMaterialCustomer' : 'isMaterial',
    mode: mode
}).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
