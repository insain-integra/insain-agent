// Форма 93 CalcRollup, элемент cjsCalc (3520). Id полей — боевой формы 93.
var qty = {{numN}};
var rollupType = ezfc_functions.get_value_from(3517, true)[0];
var rollupTypeIndex = ezfc_functions.get_value_from(3517, true, false, { return_value: 'index' })[0];
var size = ezfc_functions.get_value_from(3518, true)[0];
var sizeIndex = ezfc_functions.get_value_from(3518, true, false, { return_value: 'index' })[0];
var materialId = ezfc_functions.get_value_from(3519, true)[0];
var materialIndex = ezfc_functions.get_value_from(3519, true, false, { return_value: 'index' })[0];
var modeRaw = ezfc_functions.get_value_from(3533, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

var rollupId = 'Rollup_' + rollupType + '_' + size;

insaincalc.syncUrl({
    numN: qty,
    dpdRollup: rollupTypeIndex,
    dpdSize: sizeIndex,
    dpdPoster: materialIndex,
    rdoModeProduction: mode
});

insaincalc.calcApi('rollup', {
    quantity: Number(qty) || 1,
    rollup_id: rollupId,
    material_id: materialId || '',
    mode: mode
}).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
