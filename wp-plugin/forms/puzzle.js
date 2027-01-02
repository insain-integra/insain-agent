// Форма 79 CalcPuzzle, элемент cjsCalc (3108). Id полей — боевой формы 79.
var qty = {{numN}};
var puzzleId = ezfc_functions.get_value_from(3104, true)[0];
var fmtIndex = ezfc_functions.get_value_from(3104, true, false, { return_value: 'index' })[0];
// 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(3121, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({ numN: qty, dpdformat: fmtIndex, rdoModeProduction: mode });

insaincalc.calcApi('puzzle', {
    quantity: Number(qty) || 1,
    puzzle_id: puzzleId,
    mode: mode
}).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
