// Форма 119 CalcMagnetLamination, элемент cjsCalc (4333). Id полей — боевой формы 119.
// Форма 129 CalcMagnetPoly — второй набор в этом же файле (4669–4679, 4693, 4673).
// Развилка по имени dpdLaminat: оно есть у формы 119 и нет у формы 129.
// Id копии и боевой различаются, по ним не ветвимся.
// ckbNumber, ckbBarcode и ckbVariables уходят в calcApi (is_number, is_barcode, is_variables)
// и остаются в syncUrl. Снятая галочка — false, дефолт без них не двигается.
// Пустой код ламинации («нет») в запрос не кладём. На форме 129 поля ламинации нет:
// расчёт всегда с is_epoxy (в боевом JS isEpoxy + isLayout, печать RaflatacMW).
// Скругление при прямоугольной форме уходит как shape rectangular_rounded.
// На формах нет режима «дешевле» (value 0); ноль всё равно не подменяем на 1.
function first(raw) {
    if (raw == null || raw === '') {
        return '';
    }
    if (typeof raw === 'object') {
        return raw[0] == null ? '' : raw[0];
    }
    return raw;
}

function optionIndex(raw) {
    if (raw == null || typeof raw !== 'object' || raw[0] == null || raw[0] === '') {
        return '';
    }
    return raw[0];
}

function isChecked(raw) {
    return String(first(raw)) === 'true';
}

var isVinylForm = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdLaminat');
if (isVinylForm) {
/* form 119 */
    var qty = {{numN}};
    var width = {{numW}};
    var height = {{numH}};
    var shape = first(ezfc_functions.get_value_from(4324, true));
    var shapeIndex = optionIndex(ezfc_functions.get_value_from(4324, true, false, { return_value: 'index' }));
    var difficultyRaw = first(ezfc_functions.get_value_from(4325, true));
    var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4325, true, false, { return_value: 'index' }));
    var difficultyNum = Number(difficultyRaw);
    var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
    var materialId = first(ezfc_functions.get_value_from(4326, true));
    var materialIndex = optionIndex(ezfc_functions.get_value_from(4326, true, false, { return_value: 'index' }));
    var laminatId = first(ezfc_functions.get_value_from(4327, true));
    var laminatIndex = optionIndex(ezfc_functions.get_value_from(4327, true, false, { return_value: 'index' }));
    var isNumber = isChecked(ezfc_functions.get_value_from(4329, true));
    var isBarcode = isChecked(ezfc_functions.get_value_from(4330, true));
    var isVariables = isChecked(ezfc_functions.get_value_from(4331, true));
    var isRounding = isChecked(ezfc_functions.get_value_from(4332, true));
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    var modeRaw = first(ezfc_functions.get_value_from(4346, true));
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    var apiShape = shape || 'rectangular';
    if (isRounding && apiShape === 'rectangular') {
        apiShape = 'rectangular_rounded';
    }

    var params = {
        quantity: Number(qty) || 1,
        magnet_id: materialId,
        width_mm: Number(width) || 1,
        height_mm: Number(height) || 1,
        shape: apiShape,
        difficulty: difficulty,
        is_packing: false,
        is_number: isNumber,
        is_barcode: isBarcode,
        is_variables: isVariables,
        mode: mode
    };
    if (laminatId) {
        params.lamination_id = laminatId;
    }

    insaincalc.syncUrl({
        numN: qty,
        numW: width,
        numH: height,
        dpdShape: shapeIndex,
        dpdDifficulty: difficultyIndex,
        dpdMaterial: materialIndex,
        dpdLaminat: laminatIndex,
        ckbNumber: isNumber ? 0 : '',
        ckbBarcode: isBarcode ? 0 : '',
        ckbVariables: isVariables ? 0 : '',
        ckbRounding: isRounding ? 0 : '',
        rdoModeProduction: mode
    });
/* /form */
} else {
/* form 129 */
    var qty = {{numN}};
    var width = {{numW}};
    var height = {{numH}};
    var shape = first(ezfc_functions.get_value_from(4672, true));
    var shapeIndex = optionIndex(ezfc_functions.get_value_from(4672, true, false, { return_value: 'index' }));
    var difficultyRaw = first(ezfc_functions.get_value_from(4673, true));
    var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4673, true, false, { return_value: 'index' }));
    var difficultyNum = Number(difficultyRaw);
    var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
    var materialId = first(ezfc_functions.get_value_from(4674, true));
    var materialIndex = optionIndex(ezfc_functions.get_value_from(4674, true, false, { return_value: 'index' }));
    var isNumber = isChecked(ezfc_functions.get_value_from(4676, true));
    var isBarcode = isChecked(ezfc_functions.get_value_from(4677, true));
    var isVariables = isChecked(ezfc_functions.get_value_from(4678, true));
    var isRounding = isChecked(ezfc_functions.get_value_from(4679, true));
    // У формы 129 в радио только data-value 1 и 2. Невыбранный пункт отдаёт число 0
    // (или строку "0"), не массив и не ''. first(0) не пустой, поэтому скаляр 0 —
    // «ничего не выбрано», не режим «дешевле»: mode 1. Выбранное приходит массивом,
    // в том числе [0], и не схлопывается. Пустое → 1.
    var modeListed = ezfc_functions.get_value_from(4693, true);
    var modeRaw = first(modeListed);
    var modeNum = Number(modeRaw);
    var modeUnset = typeof modeListed !== 'object' && modeNum === 0;
    var mode = (modeUnset || modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;
    // «стандарт» — первый пункт, индекс 0, data-value 1. Id по имени: копия
    // подменяет только get_value_from, литерал 4693 на копии input не найдёт.
    if (modeUnset && typeof document !== 'undefined' && typeof ezfc_functions.get_element_id_by_name === 'function') {
        var modeElId = ezfc_functions.get_element_id_by_name(__form_id__, 'rdoModeProduction');
        var modeInput = modeElId ? document.getElementById('ezfc_element-' + modeElId + '-0') : null;
        if (modeInput) {
            modeInput.checked = true;
        }
    }

    var apiShape = shape || 'rectangular';
    if (isRounding && apiShape === 'rectangular') {
        apiShape = 'rectangular_rounded';
    }

    var params = {
        quantity: Number(qty) || 1,
        magnet_id: materialId,
        width_mm: Number(width) || 1,
        height_mm: Number(height) || 1,
        shape: apiShape,
        difficulty: difficulty,
        is_packing: false,
        is_epoxy: true,
        is_number: isNumber,
        is_barcode: isBarcode,
        is_variables: isVariables,
        mode: mode
    };

    insaincalc.syncUrl({
        numN: qty,
        numW: width,
        numH: height,
        dpdShape: shapeIndex,
        dpdDifficulty: difficultyIndex,
        dpdMaterial: materialIndex,
        ckbNumber: isNumber ? 0 : '',
        ckbBarcode: isBarcode ? 0 : '',
        ckbVariables: isVariables ? 0 : '',
        ckbRounding: isRounding ? 0 : '',
        rdoModeProduction: mode
    });
/* /form */
}

insaincalc.calcApi('magnet_laminated', params).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
