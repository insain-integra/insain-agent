// Пять форм одного slug badge. Развилка по набору полей, не по id формы.
// У формы 60 в dpdMaterial есть option value MetalBlank, у формы 31 нет.
// dpdMetallBlank есть у форм 60 и 31 и нет у форм 61, 64 и 84.
// Форма 84 — ламинация: в dpdMaterial есть PET07 и нет chkUVPrint.
// Форма 61 — после неё: в dpdMaterial есть PET07 и есть chkUVPrint.
// У формы 60 PET07 тоже есть, но её забирает MetalBlank. У формы 64 PET07 нет.
// Имена полей гравировки без фигурных скобок: ezFC ищет их во всём тексте,
// на форме 31 этих полей нет и заменяет весь расчёт на return 0.
function formHasMetalBlank(formId) {
    var elId = ezfc_functions.get_element_id_by_name(formId, 'dpdMaterial');
    var vars = (typeof ezfc_vars !== 'undefined' && ezfc_vars.element_vars)
        ? ezfc_vars.element_vars[formId]
        : null;
    var el = (vars && elId != null) ? vars[elId] : null;
    var options = el && el.options;
    if (!options || !options.length) {
        return false;
    }
    for (var i = 0; i < options.length; i++) {
        if (options[i] && options[i].value === 'MetalBlank') {
            return true;
        }
    }
    return false;
}
function formHasMaterialOption(formId, materialValue) {
    var elId = ezfc_functions.get_element_id_by_name(formId, 'dpdMaterial');
    var vars = (typeof ezfc_vars !== 'undefined' && ezfc_vars.element_vars)
        ? ezfc_vars.element_vars[formId]
        : null;
    var el = (vars && elId != null) ? vars[elId] : null;
    var options = el && el.options;
    if (!options || !options.length) {
        return false;
    }
    for (var i = 0; i < options.length; i++) {
        if (options[i] && options[i].value === materialValue) {
            return true;
        }
    }
    return false;
}
var isPolyPin = formHasMetalBlank(__form_id__);
var isPolyBadge = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdMetallBlank');
var isLamination = formHasMaterialOption(__form_id__, 'PET07')
    && !ezfc_functions.get_element_id_by_name(__form_id__, 'chkUVPrint');
var isPins = formHasMaterialOption(__form_id__, 'PET07');

function optionIndex(raw) {
    if (raw == null || typeof raw !== 'object' || raw[0] == null || raw[0] === '') {
        return '';
    }
    return raw[0];
}

if (isPolyPin) {
/* form 60 */
// Форма 60 CalcPolyPin, элемент cjsCalc (2447). Id полей — боевой формы 60.
// Пока материал не MetalBlank: печать, смола и пустой рез, как у формы 31.
// MetalBlank: заготовка и полимерный стикер. Сложность стикера считает порт по pins.json.
// dpdMetallBlank на других материалах в calcApi не уходит, только в URL.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(2444, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(2444, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(2440, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(2440, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var metalBlankId = ezfc_functions.get_value_from(2464, true)[0];
var metalIndex = optionIndex(ezfc_functions.get_value_from(2464, true, false, { return_value: 'index' }));
var hasPocket = ezfc_functions.get_value_from(2441, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(2442, true) == 'isPacking';
var attachmentId = ezfc_functions.get_value_from(2445, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(2445, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
// У формы 60 в радио только 0 и 1.
var modeRaw = ezfc_functions.get_value_from(2460, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;
var isMetal = materialId === 'MetalBlank';

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    dpdMaterial: materialIndex,
    dpdDifficulty: difficultyIndex,
    dpdMetallBlank: metalIndex,
    chkPocket: hasPocket ? 0 : '',
    chkPacking: isPacking ? 0 : '',
    dpdAttachment: attachmentIndex,
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    width: width,
    height: height,
    difficulty: difficulty,
    material_id: materialId,
    is_print: !isMetal,
    is_epoxy: !isMetal,
    is_packing: isPacking,
    mode: mode
};
if (!isMetal) {
    params.color = '4+0';
}
if (isMetal) {
    params.metal_blank_id = metalBlankId;
    params.is_epoxy_sticker = true;
}
if (hasPocket) {
    params.pocket_id = 'Pocket';
}
if (attachmentId && attachmentId !== 'No') {
    params.attachment_id = attachmentId;
}
/* /form */
} else if (isPolyBadge) {
/* form 31 */
// Форма 31 CalcPolyBadge, элемент cjsCalc (2576). Id полей — боевой формы 31.
// Боевой cjsCalc всегда ставит isEpoxy, isPrint и пустой isCutLaser, пока материал не MetalBlank.
// В dpdMaterial нет MetalBlank (условное скрытие на option id 30 мёртвое): dpdMetallBlank
// на цену не влияет и в calcApi не уходит, только в URL.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(2566, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(2566, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(2569, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(2569, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var metalIndex = optionIndex(ezfc_functions.get_value_from(2570, true, false, { return_value: 'index' }));
var hasPocket = ezfc_functions.get_value_from(2571, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(2572, true) == 'isPacking';
var attachmentId = ezfc_functions.get_value_from(2574, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(2574, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
// У формы 31 в радио только 0 и 1.
var modeRaw = ezfc_functions.get_value_from(2589, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    dpdMaterial: materialIndex,
    dpdDifficulty: difficultyIndex,
    dpdMetallBlank: metalIndex,
    chkPocket: hasPocket ? 0 : '',
    chkPacking: isPacking ? 0 : '',
    dpdAttachment: attachmentIndex,
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    width: width,
    height: height,
    difficulty: difficulty,
    material_id: materialId,
    is_print: true,
    color: '4+0',
    is_epoxy: true,
    is_packing: isPacking,
    mode: mode
};
if (hasPocket) {
    params.pocket_id = 'Pocket';
}
if (attachmentId && attachmentId !== 'No') {
    params.attachment_id = attachmentId;
}
/* /form */
} else if (isLamination) {
/* form 84 */
// Форма 84 CalcBadgeLamination, элемент cjsCalc (3259). Id полей — боевой формы 84.
// Боевой cjsCalc всегда ставит isPrint и пустой isCutLaser. Смолы и УФ нет.
// Сложность уходит в API: при печати без смолы цену не меняет.
// У формы 84 в радио только 0 и 1.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(3249, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(3249, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(3252, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(3252, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var hasPocket = ezfc_functions.get_value_from(3254, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(3255, true) == 'isPacking';
var attachmentId = ezfc_functions.get_value_from(3257, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(3257, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(3272, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    dpdMaterial: materialIndex,
    dpdDifficulty: difficultyIndex,
    chkPocket: hasPocket ? 0 : '',
    chkPacking: isPacking ? 0 : '',
    dpdAttachment: attachmentIndex,
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    width: width,
    height: height,
    difficulty: difficulty,
    material_id: materialId,
    is_print: true,
    color: '4+0',
    is_packing: isPacking,
    mode: mode
};
if (hasPocket) {
    params.pocket_id = 'Pocket';
}
if (attachmentId && attachmentId !== 'No') {
    params.attachment_id = attachmentId;
}
/* /form */
} else if (isPins) {
/* form 61 */
// Форма 61 CalcPins, элемент cjsCalc (2478). Id полей — боевой формы 61.
// Одна форма на трёх товарах. Боевой cjsCalc не ставит isPrint:
// лазерная резка, крепление и упаковка. isAdhesiveLayer на форме нет.
// Размер гравировки читается по id: плейсхолдера этих полей на форме 31 нет.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(2468, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(2468, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(2471, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(2471, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var hasPocket = ezfc_functions.get_value_from(2473, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(2474, true) == 'isPacking';
var isEpoxy = ezfc_functions.get_value_from(2495, true) == 'isEpoxy';
var isGrave = ezfc_functions.get_value_from(2496, true) == 'isGrave';
var graveWRaw = ezfc_functions.get_value_from(2498, true);
var graveHRaw = ezfc_functions.get_value_from(2499, true);
var graveW = Number(String(graveWRaw == null ? '' : graveWRaw).replace(',', '.')) || 0;
var graveH = Number(String(graveHRaw == null ? '' : graveHRaw).replace(',', '.')) || 0;
var isUvPrint = ezfc_functions.get_value_from(2497, true) == 'isUVPrint';
var color = ezfc_functions.get_value_from(2500, true)[0] || '4+0';
var colorIndex = optionIndex(ezfc_functions.get_value_from(2500, true, false, { return_value: 'index' }));
var attachmentId = ezfc_functions.get_value_from(2476, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(2476, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
// У формы 61 в радио только 0 и 1.
var modeRaw = ezfc_functions.get_value_from(2491, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    dpdMaterial: materialIndex,
    dpdDifficulty: difficultyIndex,
    chkPocket: hasPocket ? 0 : '',
    chkPacking: isPacking ? 0 : '',
    dpdAttachment: attachmentIndex,
    chkGrave: isGrave ? 0 : '',
    numGraveW: graveW,
    numGraveH: graveH,
    chkUVPrint: isUvPrint ? 0 : '',
    dpdColor: colorIndex,
    chkEpoxy: isEpoxy ? 0 : '',
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    width: width,
    height: height,
    difficulty: difficulty,
    material_id: materialId,
    is_print: false,
    is_uv_print: isUvPrint,
    color: color,
    is_epoxy: isEpoxy,
    is_packing: isPacking,
    mode: mode
};
if (hasPocket) {
    params.pocket_id = 'Pocket';
}
if (isGrave) {
    params.is_grave = 2;
    params.is_grave_fill = [graveW, graveH];
}
if (attachmentId && attachmentId !== 'No') {
    params.attachment_id = attachmentId;
}
/* /form */
} else {
/* form 64 */
// Форма 64 CalcBadge, элемент cjsCalc (2613). Id полей — боевой формы 64.
// Опция AdhesiveLayer50 в dpdAttachment (2610) пишется в syncUrl,
// но в calcApi не уходит (ветка isAdhesiveLayer в badge не портирована).
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(2598, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(2598, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(2599, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(2599, true, false, { return_value: 'index' }));
var difficulty = Number(difficultyRaw) || 1;
var hasPocket = ezfc_functions.get_value_from(2600, true) == 'Pocket';
var isGrave = ezfc_functions.get_value_from(2603, true) == 'isGrave';
// Размер гравировки читается по id 2604/2605: плейсхолдера этих полей на форме 31 нет.
var graveWRaw = ezfc_functions.get_value_from(2604, true);
var graveHRaw = ezfc_functions.get_value_from(2605, true);
var graveW = Number(String(graveWRaw == null ? '' : graveWRaw).replace(',', '.')) || 0;
var graveH = Number(String(graveHRaw == null ? '' : graveHRaw).replace(',', '.')) || 0;
var isUvPrint = ezfc_functions.get_value_from(2607, true) == 'isUVPrint';
var color = ezfc_functions.get_value_from(2608, true)[0] || '4+0';
var colorIndex = optionIndex(ezfc_functions.get_value_from(2608, true, false, { return_value: 'index' }));
var isEpoxy = ezfc_functions.get_value_from(2609, true) == 'isEpoxy';
var attachmentId = ezfc_functions.get_value_from(2610, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(2610, true, false, { return_value: 'index' }));
var isPacking = ezfc_functions.get_value_from(2611, true) == 'isPacking';
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(2626, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    dpdMaterial: materialIndex,
    dpdDifficulty: difficultyIndex,
    chkPocket: hasPocket ? 0 : '',
    chkGrave: isGrave ? 0 : '',
    numGraveW: graveW,
    numGraveH: graveH,
    chkUVPrint: isUvPrint ? 0 : '',
    dpdColor: colorIndex,
    chkEpoxy: isEpoxy ? 0 : '',
    dpdAttachment: attachmentIndex,
    chkPacking: isPacking ? 0 : '',
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    width: width,
    height: height,
    difficulty: difficulty,
    material_id: materialId,
    is_print: false,
    is_uv_print: isUvPrint,
    color: color,
    is_epoxy: isEpoxy,
    is_packing: isPacking,
    mode: mode
};
if (hasPocket) {
    params.pocket_id = 'Pocket';
}
if (isGrave) {
    params.is_grave = 2;
    params.is_grave_fill = [graveW, graveH];
}
if (attachmentId && attachmentId !== 'No' && attachmentId !== 'AdhesiveLayer50') {
    params.attachment_id = attachmentId;
}
/* /form */
}

insaincalc.calcApi('badge', params).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
