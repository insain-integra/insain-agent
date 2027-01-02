// Пять форм одного slug badge. Развилка по набору полей, не по id формы.
// У формы 124 в dpdMaterial есть option value MetalBlank, у формы 123 нет.
// dpdMetallBlank есть у форм 124 и 123 и нет у форм 125, 114 и 126.
// Форма 126 — ламинация: в dpdMaterial есть PET07 и нет chkUVPrint.
// Форма 125 — после неё: в dpdMaterial есть PET07 и есть chkUVPrint.
// У формы 124 PET07 тоже есть, но её забирает MetalBlank. У формы 114 PET07 нет.
// Имена полей гравировки без фигурных скобок: ezFC ищет их во всём тексте,
// на форме 123 этих полей нет и заменяет весь расчёт на return 0.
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
/* form 124 */
// Форма 124 CalcPolyPin, элемент cjsCalc (4528). Id полей — боевой формы 124.
// Пока материал не MetalBlank: печать, смола и пустой рез, как у формы 123.
// MetalBlank: заготовка и полимерный стикер. Сложность стикера считает порт по pins.json.
// dpdMetallBlank на других материалах в calcApi не уходит, только в URL.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(4518, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(4518, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(4521, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4521, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var metalBlankId = ezfc_functions.get_value_from(4522, true)[0];
var metalIndex = optionIndex(ezfc_functions.get_value_from(4522, true, false, { return_value: 'index' }));
var hasPocket = ezfc_functions.get_value_from(4523, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(4524, true) == 'isPacking';
var attachmentId = ezfc_functions.get_value_from(4526, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(4526, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
// У формы 124 в радио только 0 и 1.
var modeRaw = ezfc_functions.get_value_from(4541, true)[0];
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
/* form 123 */
// Форма 123 CalcPolyBadge, элемент cjsCalc (4498). Id полей — боевой формы 123.
// Боевой cjsCalc всегда ставит isEpoxy, isPrint и пустой isCutLaser, пока материал не MetalBlank.
// В dpdMaterial нет MetalBlank (условное скрытие на option id 30 мёртвое): dpdMetallBlank
// на цену не влияет и в calcApi не уходит, только в URL.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(4488, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(4488, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(4491, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4491, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var metalIndex = optionIndex(ezfc_functions.get_value_from(4492, true, false, { return_value: 'index' }));
var hasPocket = ezfc_functions.get_value_from(4493, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(4494, true) == 'isPacking';
var attachmentId = ezfc_functions.get_value_from(4496, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(4496, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
// У формы 123 в радио только 0 и 1.
var modeRaw = ezfc_functions.get_value_from(4511, true)[0];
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
/* form 126 */
// Форма 126 CalcBadgeLamination, элемент cjsCalc (4594). Id полей — боевой формы 126.
// Боевой cjsCalc всегда ставит isPrint и пустой isCutLaser. Смолы и УФ нет.
// Сложность уходит в API: при печати без смолы цену не меняет.
// У формы 126 в радио только 0 и 1.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(4585, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(4585, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(4588, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4588, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var hasPocket = ezfc_functions.get_value_from(4589, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(4590, true) == 'isPacking';
var attachmentId = ezfc_functions.get_value_from(4592, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(4592, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(4607, true)[0];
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
/* form 125 */
// Форма 125 CalcPins, элемент cjsCalc (4565). Id полей — боевой формы 125.
// Одна форма на трёх товарах. Боевой cjsCalc не ставит isPrint:
// лазерная резка, крепление и упаковка. isAdhesiveLayer на форме нет.
// Размер гравировки читается по id: плейсхолдера этих полей на форме 123 нет.
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(4550, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(4550, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(4551, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4551, true, false, { return_value: 'index' }));
var difficultyNum = Number(difficultyRaw);
var difficulty = (difficultyRaw === '' || difficultyRaw == null || isNaN(difficultyNum)) ? 1 : difficultyNum;
var hasPocket = ezfc_functions.get_value_from(4552, true) == 'Pocket';
var isPacking = ezfc_functions.get_value_from(4563, true) == 'isPacking';
var isEpoxy = ezfc_functions.get_value_from(4561, true) == 'isEpoxy';
var isGrave = ezfc_functions.get_value_from(4555, true) == 'isGrave';
var graveWRaw = ezfc_functions.get_value_from(4556, true);
var graveHRaw = ezfc_functions.get_value_from(4557, true);
var graveW = Number(String(graveWRaw == null ? '' : graveWRaw).replace(',', '.')) || 0;
var graveH = Number(String(graveHRaw == null ? '' : graveHRaw).replace(',', '.')) || 0;
var isUvPrint = ezfc_functions.get_value_from(4559, true) == 'isUVPrint';
var color = ezfc_functions.get_value_from(4560, true)[0] || '4+0';
var colorIndex = optionIndex(ezfc_functions.get_value_from(4560, true, false, { return_value: 'index' }));
var attachmentId = ezfc_functions.get_value_from(4562, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(4562, true, false, { return_value: 'index' }));
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
// У формы 125 в радио только 0 и 1.
var modeRaw = ezfc_functions.get_value_from(4578, true)[0];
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
/* form 114 */
// Форма 114 CalcBadge, элемент cjsCalc (4198). Id полей — боевой формы 114.
// Опция AdhesiveLayer50 в dpdAttachment (4195) пишется в syncUrl,
// но в calcApi не уходит (ветка isAdhesiveLayer в badge не портирована).
var qty = {{numN}};
var width = Number(String({{numW}}).replace(',', '.')) || 0;
var height = Number(String({{numH}}).replace(',', '.')) || 0;
var materialId = ezfc_functions.get_value_from(4183, true)[0];
var materialIndex = optionIndex(ezfc_functions.get_value_from(4183, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(4184, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4184, true, false, { return_value: 'index' }));
var difficulty = Number(difficultyRaw) || 1;
var hasPocket = ezfc_functions.get_value_from(4185, true) == 'Pocket';
var isGrave = ezfc_functions.get_value_from(4188, true) == 'isGrave';
// Размер гравировки читается по id 4189/4190: плейсхолдера этих полей на форме 123 нет.
var graveWRaw = ezfc_functions.get_value_from(4189, true);
var graveHRaw = ezfc_functions.get_value_from(4190, true);
var graveW = Number(String(graveWRaw == null ? '' : graveWRaw).replace(',', '.')) || 0;
var graveH = Number(String(graveHRaw == null ? '' : graveHRaw).replace(',', '.')) || 0;
var isUvPrint = ezfc_functions.get_value_from(4192, true) == 'isUVPrint';
var color = ezfc_functions.get_value_from(4193, true)[0] || '4+0';
var colorIndex = optionIndex(ezfc_functions.get_value_from(4193, true, false, { return_value: 'index' }));
var isEpoxy = ezfc_functions.get_value_from(4194, true) == 'isEpoxy';
var attachmentId = ezfc_functions.get_value_from(4195, true)[0];
var attachmentIndex = optionIndex(ezfc_functions.get_value_from(4195, true, false, { return_value: 'index' }));
var isPacking = ezfc_functions.get_value_from(4196, true) == 'isPacking';
// 0 — «cтандарт». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(4211, true)[0];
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
