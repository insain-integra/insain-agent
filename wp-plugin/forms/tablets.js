// Форма 120 CalcTabs, элемент cjsCalc (4386). Id полей — боевой формы 120.
// Древко (is_shaft) портировано в tablets.py, но в ветке формы 120 (как и chkAdhesiveLayer
// и фрезеровка формы 120) пока пишется в syncUrl и в calcApi не передаётся.
// Не-API поля (dpdTypeCut, древко, клеевой слой) сохраняются в URL.
// Форма 121 CalcStands — второй набор в этом же файле (4405, 4406, 4407, 4408, 4409,
// 4411, 4416, 4417, 4418, 4420, 4421, 4422, 4425, 4426, 4427, 4415, 4451, 4413,
// 4414, 4412, 4431, 4432, 4433, 4434, 4435, 4436).
// Форма 122 CalcHashtags — третий набор (4457, 4460, 4461, 4462, 4463, 4464, 4466, 4481, 4458).
// Форма 130 CalcTabs9May — четвёртый набор (4699, 4701, 4716, 4700). Материал PVC5, резка
// KeencutEvolutionE2, экосольвент Technojet160ECO и древко PlasticShaft зашиты, как в боевом cjsCalc.
// Форма 131 CalcShild — пятый набор (4722, 4723, 4724, 4725, 4727, 4728, 4730, 4745).
// Резак металла AccusheadPro12, лазер (sizeItem = min(ширина, высота), плотность 0, сложность 1, длина 0),
// УФ RimalSuvUV 4+1 разрешение 2 и материал isMaterial зашиты, как в боевом cjsCalc.
// Гравировка уходит в API только вместе с лазером: calcTablets читает isGrave внутри calcLaser.
// Клеевой слой — только URL. Файл макета fluAtrwork в URL и в API не пишется.
// Развилка по именам полей, не по id копии: dpdFormat — форма 130, dpdProfile — форма 121,
// inpText — форма 122, mtxCut без dpdTypeCut — форма 131 (у 120 есть оба поля).
// Плейсхолдеры полей только формы 121 или 122 в файле нельзя: на форме 120 ezFC заменит весь расчёт на return 0.
// Плейсхолдер numLengthShaft в файле нельзя: поля нет у форм 121 и 122, ezFC заменит весь расчёт на return 0.
// Плейсхолдеры numW и numH в файле нельзя: поля нет у формы 130.
// Резка формы 121 в боевом cjsCalc зашита: isCutManual / KeencutEvolutionE2, материал — isMaterial.
// Рамка, подвесы, EVA и карманы уходят в calcApi. Подвес меняет цену только вместе с рамкой, как calcFrame.
// Резка формы 122 — лазер или фрезер. Длина реза букв: (высота + ширина / длина текста) * 2 * длина текста * 1.3.
function optionIndex(raw) {
    if (raw == null || typeof raw !== 'object' || raw[0] == null || raw[0] === '') {
        return '';
    }
    return raw[0];
}

function numFrom(raw) {
    var val = Array.isArray(raw) ? raw[0] : raw;
    var n = Number(String(val == null ? '' : val).replace(',', '.'));
    return isNaN(n) ? 0 : n;
}

var isTabs9May = typeof ezfc_functions.get_element_id_by_name === 'function'
    && ezfc_functions.get_element_id_by_name(__form_id__, 'dpdFormat');
var isStands = typeof ezfc_functions.get_element_id_by_name === 'function'
    && ezfc_functions.get_element_id_by_name(__form_id__, 'dpdProfile');
var isHashtags = typeof ezfc_functions.get_element_id_by_name === 'function'
    && ezfc_functions.get_element_id_by_name(__form_id__, 'inpText');
var isShields = typeof ezfc_functions.get_element_id_by_name === 'function'
    && ezfc_functions.get_element_id_by_name(__form_id__, 'mtxCut')
    && !ezfc_functions.get_element_id_by_name(__form_id__, 'dpdTypeCut');
if (isTabs9May) {
/* form 130 */
    var qty = {{numN}};
    var formatRaw = ezfc_functions.get_value_from(4700, true);
    var formatIndex = optionIndex(ezfc_functions.get_value_from(4700, true, false, { return_value: 'index' }));
    // Значение dpdFormat — «ширина, высота» в мм, например «297,420».
    var formatText = formatRaw;
    if (Array.isArray(formatRaw)) {
        formatText = formatRaw[0];
    } else if (formatRaw != null && typeof formatRaw === 'object') {
        formatText = formatRaw[0];
    }
    var formatParts = String(formatText == null ? '' : formatText).split(',');
    var width = parseInt(formatParts[0], 10);
    var height = parseInt(formatParts.length > 1 ? formatParts[1] : '', 10);
    if (isNaN(width)) width = 0;
    if (isNaN(height)) height = 0;
    var shaftLen = numFrom(ezfc_functions.get_value_from(4701, true)) || 1;
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // У формы 130 в радио только 1 и 2.
    var modeRaw = ezfc_functions.get_value_from(4716, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        dpdFormat: formatIndex,
        numLengthShaft: shaftLen,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        width: width,
        height: height,
        material_id: 'PVC5',
        material_mode: 'isMaterial',
        is_cut_manual: 'KeencutEvolutionE2',
        is_print: {
            printer_id: 'Technojet160ECO',
            resolution: 1,
            surface: 'plain',
            color: '4+0'
        },
        is_shaft: {
            shaft_id: 'PlasticShaft',
            length: shaftLen
        },
        mode: mode
    };

    insaincalc.calcApi('tablets', params).then(function (calcCost) {
        insaincalc.showResult(calcCost, qty, __form_id__);
    }).catch(function (err) {
        insaincalc.showError(err, __form_id__);
    });
/* /form */
} else if (isStands) {
/* form 121 */
    var qty = numFrom(ezfc_functions.get_value_from(4405));
    var width = numFrom(ezfc_functions.get_value_from(4406, true));
    var height = numFrom(ezfc_functions.get_value_from(4407, true));
    var materialId = ezfc_functions.get_value_from(4408, true)[0] || '';
    var materialIndex = optionIndex(ezfc_functions.get_value_from(4408, true, false, { return_value: 'index' }));
    var applicationId = ezfc_functions.get_value_from(4409, true)[0] || '';
    var applicationIndex = optionIndex(ezfc_functions.get_value_from(4409, true, false, { return_value: 'index' }));
    var color = ezfc_functions.get_value_from(4411, true)[0] || '4+0';
    var colorIndex = optionIndex(ezfc_functions.get_value_from(4411, true, false, { return_value: 'index' }));
    var customPrintSize = ezfc_functions.get_value_from(4412, true)[0] == '1';
    var printW = numFrom(ezfc_functions.get_value_from(4413, true));
    var printH = numFrom(ezfc_functions.get_value_from(4414, true));
    var printSize = customPrintSize
        ? [printW > 0 ? printW : width, printH > 0 ? printH : height]
        : [width, height];
    var edgeId = ezfc_functions.get_value_from(4417, true)[0] || 'isCutEdge';
    var edgeIndex = optionIndex(ezfc_functions.get_value_from(4417, true, false, { return_value: 'index' }));
    var laminatId = ezfc_functions.get_value_from(4416, true)[0] || 'No';
    var laminatIndex = optionIndex(ezfc_functions.get_value_from(4416, true, false, { return_value: 'index' }));
    var bgMaterialId = ezfc_functions.get_value_from(4415, true)[0] || '';
    var bgMaterialIndex = optionIndex(ezfc_functions.get_value_from(4415, true, false, { return_value: 'index' }));
    var appMaterialId = ezfc_functions.get_value_from(4418, true)[0] || '';
    var appMaterialIndex = optionIndex(ezfc_functions.get_value_from(4418, true, false, { return_value: 'index' }));
    var appW = numFrom(ezfc_functions.get_value_from(4420, true));
    var appH = numFrom(ezfc_functions.get_value_from(4421, true));
    var appColors = numFrom(ezfc_functions.get_value_from(4422)) || 1;
    var appSizeItem = numFrom(ezfc_functions.get_value_from(4425));
    var appDensityRaw = ezfc_functions.get_value_from(4426, true);
    var appDensity = Number(String(appDensityRaw == null ? '' : appDensityRaw).replace('%', '').replace(',', '.'));
    if (isNaN(appDensity)) appDensity = 0;
    var appDensityFactor = numFrom(ezfc_functions.get_value_from(4426));
    var appDifficultyRaw = ezfc_functions.get_value_from(4427, true)[0];
    var appDifficultyNum = Number(appDifficultyRaw);
    var appDifficulty = (appDifficultyRaw === '' || appDifficultyRaw == null || isNaN(appDifficultyNum)) ? 1 : appDifficultyNum;
    var appDifficultyIndex = optionIndex(ezfc_functions.get_value_from(4427, true, false, { return_value: 'index' }));
    var profileId = ezfc_functions.get_value_from(4431, true)[0] || '';
    var profileIndex = optionIndex(ezfc_functions.get_value_from(4431, true, false, { return_value: 'index' }));
    var hangerId = ezfc_functions.get_value_from(4432, true)[0] || '';
    var hangerIndex = optionIndex(ezfc_functions.get_value_from(4432, true, false, { return_value: 'index' }));
    var numHangers = numFrom(ezfc_functions.get_value_from(4433, true));
    var foamId = ezfc_functions.get_value_from(4434, true)[0] || '';
    var foamIndex = optionIndex(ezfc_functions.get_value_from(4434, true, false, { return_value: 'index' }));
    var foamW = numFrom(ezfc_functions.get_value_from(4435, true));
    var foamH = numFrom(ezfc_functions.get_value_from(4436, true));
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // У формы 121 в радио только 1 и 2; пустое всё равно не превращаем нулём в единицу через ||.
    var modeRaw = ezfc_functions.get_value_from(4451, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    // Карманы — повторяемая форма. get_value_from ряды не обходит, читаем DOM как боевой cjsCalc.
    // Окантовка в боевом расчёте зашита: borderID Avery500c.
    var pockets = [];
    var pocketRoot = document.getElementsByClassName('setPockets')[0];
    var pocketList = pocketRoot ? pocketRoot.getElementsByClassName('ezfc-repeatable-form-elements')[0] : null;
    var pocketRows = pocketList ? pocketList.getElementsByClassName('ezfc-element-wrapper-repeatable_form') : [];
    for (var pocketI = 0; pocketI < pocketRows.length; pocketI++) {
        var pocketRow = pocketRows[pocketI];
        var pocketCountEl = pocketRow.getElementsByClassName('countPocket')[0];
        var pocketN = pocketCountEl ? Number(pocketCountEl.value) : 0;
        if (!(pocketN > 0)) continue;
        var pocketSelect = pocketRow.getElementsByClassName('idPocket')[0];
        var pocketId = '';
        if (pocketSelect && pocketSelect.options && pocketSelect.selectedIndex >= 0) {
            var pocketOpt = pocketSelect.options[pocketSelect.selectedIndex];
            pocketId = pocketOpt.getAttribute('data-value') || '';
        }
        if (pocketId && pocketId !== 'no' && pocketId !== '0') {
            pockets.push({ pocket_id: pocketId, n: pocketN, border_id: 'Avery500c' });
        }
    }

    insaincalc.syncUrl({
        numN: qty,
        numW: width,
        numH: height,
        dpdMaterial: materialIndex,
        dpdApplication: applicationIndex,
        dpdColor: colorIndex,
        ckbSize: customPrintSize ? 0 : '',
        numPrintW: printW,
        numPrintH: printH,
        dpdEdge: edgeIndex,
        dpdRollWideLaminat: laminatIndex,
        dpdBackgroudMaterial: bgMaterialIndex,
        dpdApplicationMaterial: appMaterialIndex,
        numApplicationW: appW,
        numApplicationH: appH,
        numFilm: appColors,
        numSizeItem: appSizeItem,
        numDensity: appDensity,
        dpdFilmDifficulty: appDifficultyIndex,
        dpdProfile: profileIndex,
        dpdHanger: hangerIndex,
        numHangers: numHangers,
        dpd: foamIndex,
        numFoamW: foamW,
        numFoamH: foamH,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        width: width,
        height: height,
        material_id: String(materialId),
        material_mode: 'isMaterial',
        is_cut_manual: 'KeencutEvolutionE2',
        mode: mode
    };

    if (String(applicationId) === 'isUVPrint') {
        params.is_uv_print = {
            printer_id: 'PrintUV',
            resolution: 0,
            surface: 'plain',
            color: String(color || '4+0'),
            double_application: false
        };
    } else if (String(applicationId) === 'isECOPrint') {
        params.is_print = {
            printer_id: 'Technojet160ECO',
            double_application: false,
            is_edge: String(edgeId || 'isCutEdge'),
            is_lamination: Boolean(laminatId && String(laminatId) !== 'No' && String(laminatId) !== '0'),
            size: printSize
        };
    } else if (String(applicationId) === 'isLatexPrint') {
        params.is_print = {
            printer_id: 'HPLatex335',
            double_application: false,
            is_edge: String(edgeId || 'isCutEdge'),
            is_lamination: false,
            size: printSize
        };
    } else if (String(applicationId) === 'isBackgroundFilm' && bgMaterialId && String(bgMaterialId) !== '0') {
        params.is_background_film = {
            material_id: String(bgMaterialId),
            is_edge: String(edgeId || 'isCutEdge'),
            size: printSize
        };
    }

    if (appMaterialId && String(appMaterialId) !== '0') {
        params.is_film = {
            material_id: String(appMaterialId),
            size: [appW > 0 ? appW : width, appH > 0 ? appH : height],
            size_item: appSizeItem > 0 ? appSizeItem : (appW > 0 ? appW : width),
            density: appDensityFactor,
            difficulty: appDifficulty,
            color: appColors,
            double_application: false
        };
    }

    if (pockets.length) {
        params.is_pocket = pockets;
    }
    if (profileId && profileId !== 'no' && profileId !== '0') {
        params.is_frame = {
            profile_id: String(profileId),
            segments: [[width, 2], [height, 2]]
        };
    }
    if (hangerId && hangerId !== 'no' && hangerId !== '0') {
        params.is_hanger = {
            hanger_id: String(hangerId),
            num_hanger: numHangers > 0 ? numHangers : 0
        };
    }
    if (foamId && foamId !== 'no' && foamId !== '0') {
        params.is_eva_foam = {
            eva_foam_id: String(foamId),
            size: [foamW > 0 ? foamW : 0, foamH > 0 ? foamH : 0]
        };
    }

    insaincalc.calcApi('tablets', params).then(function (calcCost) {
        insaincalc.showResult(calcCost, qty, __form_id__);
    }).catch(function (err) {
        insaincalc.showError(err, __form_id__);
    });
/* /form */
} else if (isHashtags) {
/* form 122 */
    var qty = numFrom(ezfc_functions.get_value_from(4457));
    var width = numFrom(ezfc_functions.get_value_from(4460, true));
    var height = numFrom(ezfc_functions.get_value_from(4461, true));
    var textRaw = ezfc_functions.get_value_from(4458, true);
    var text = '';
    if (Array.isArray(textRaw)) {
        text = String(textRaw[0] == null ? '' : textRaw[0]);
    } else if (textRaw != null && typeof textRaw === 'object') {
        text = String(textRaw[0] == null ? '' : textRaw[0]);
    } else {
        text = String(textRaw == null ? '' : textRaw);
    }
    var materialId = ezfc_functions.get_value_from(4462, true)[0] || '';
    var materialIndex = optionIndex(ezfc_functions.get_value_from(4462, true, false, { return_value: 'index' }));
    var cutId = ezfc_functions.get_value_from(4463, true)[0] || '';
    var cutIndex = optionIndex(ezfc_functions.get_value_from(4463, true, false, { return_value: 'index' }));
    var applicationId = ezfc_functions.get_value_from(4464, true)[0] || '';
    var applicationIndex = optionIndex(ezfc_functions.get_value_from(4464, true, false, { return_value: 'index' }));
    var color = ezfc_functions.get_value_from(4466, true)[0] || '4+0';
    var colorIndex = optionIndex(ezfc_functions.get_value_from(4466, true, false, { return_value: 'index' }));
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // У формы 122 в радио только 1 и 2.
    var modeRaw = ezfc_functions.get_value_from(4481, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        numW: width,
        numH: height,
        inpText: text,
        dpdMaterial: materialIndex,
        dpdCut: cutIndex,
        dpdApplication: applicationIndex,
        dpdColor: colorIndex,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        width: width,
        height: height,
        material_id: String(materialId),
        material_mode: 'isMaterial',
        mode: mode
    };

    if (String(cutId) === 'isCutLaser' || String(cutId) === 'isCutMilling') {
        var sizeItem = Math.min(width, height);
        var textLen = text.length;
        var lenCut = textLen > 0 ? (height + width / textLen) * 2 * textLen * 1.3 : 0;
        var cutParams = {
            size_item: sizeItem,
            density: 0,
            difficulty: 1,
            len_cut: lenCut
        };
        if (String(cutId) === 'isCutLaser') {
            params.is_cut_laser = cutParams;
        } else {
            params.is_cut_milling = cutParams;
        }
    }

    if (String(applicationId) === 'isUVPrint') {
        params.is_uv_print = {
            printer_id: 'PrintUV',
            resolution: 1,
            surface: 'plain',
            color: String(color || '4+0'),
            double_application: false
        };
    }

    insaincalc.calcApi('tablets', params).then(function (calcCost) {
        insaincalc.showResult(calcCost, qty, __form_id__);
    }).catch(function (err) {
        insaincalc.showError(err, __form_id__);
    });
/* /form */
} else if (isShields) {
/* form 131 */
    var qty = {{numN}};
    var width = numFrom(ezfc_functions.get_value_from(4723, true));
    var height = numFrom(ezfc_functions.get_value_from(4724, true));
    var materialId = ezfc_functions.get_value_from(4725, true)[0] || '';
    var materialIndex = optionIndex(ezfc_functions.get_value_from(4725, true, false, { return_value: 'index' }));
    var cutId = ezfc_functions.get_value_from(4727, true)[0] || '';
    var cutIndex = optionIndex(ezfc_functions.get_value_from(4727, true, false, { return_value: 'index' }));
    var applicationId = ezfc_functions.get_value_from(4728, true)[0] || '';
    var applicationIndex = optionIndex(ezfc_functions.get_value_from(4728, true, false, { return_value: 'index' }));
    var hasAdhesiveLayer = ezfc_functions.get_value_from(4730, false) == 1;
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // У формы 131 в радио только 1 («стандарт») и 2 («быстрее»).
    var modeRaw = ezfc_functions.get_value_from(4745, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        numW: width,
        numH: height,
        dpdMaterial: materialIndex,
        dpdCut: cutIndex,
        dpdApplication: applicationIndex,
        chkAdhesiveLayer: hasAdhesiveLayer ? 0 : '',
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        width: width,
        height: height,
        material_id: String(materialId),
        material_mode: 'isMaterial',
        mode: mode
    };

    if (String(cutId) === 'isCutManualMetal') {
        params.is_cut_manual_metal = 'AccusheadPro12';
    } else if (String(cutId) === 'isCutLaser') {
        var sizeItem = Math.min(width, height);
        params.is_cut_laser = {
            size_item: sizeItem,
            density: 0,
            difficulty: 1,
            len_cut: 0
        };
        // isGrave в calcTablets читается только из calcLaser, то есть при раскрое лазером.
        if (String(applicationId) === 'isGrave') {
            params.is_grave = 2;
            params.is_grave_fill = [width, height];
        }
    }

    if (String(applicationId) === 'isUVPrint') {
        // Боевой cjsCalc пишет surface isPlain; API сводит isPlain и plain к одному значению.
        params.is_uv_print = {
            printer_id: 'RimalSuvUV',
            resolution: 2,
            surface: 'plain',
            color: '4+1'
        };
    } else if (String(applicationId) === 'isSublimation') {
        params.is_sublimation = true;
    }

    insaincalc.calcApi('tablets', params).then(function (calcCost) {
        insaincalc.showResult(calcCost, qty, __form_id__);
    }).catch(function (err) {
        insaincalc.showError(err, __form_id__);
    });
/* /form */
} else {
/* form 120 */
var qty = {{numN}};
var width = numFrom(ezfc_functions.get_value_from(4353, true));
var height = numFrom(ezfc_functions.get_value_from(4354, true));
var materialId = ezfc_functions.get_value_from(4355, true)[0] || '';
var materialIndex = optionIndex(ezfc_functions.get_value_from(4355, true, false, { return_value: 'index' }));
var materialMode = ezfc_functions.get_value_from(4356, true)[0] || 'isMaterial';
var materialModeIndex = optionIndex(ezfc_functions.get_value_from(4356, true, false, { return_value: 'index' }));
var typeCutIndex = optionIndex(ezfc_functions.get_value_from(4358, true, false, { return_value: 'index' }));
var cutId = ezfc_functions.get_value_from(4359, true)[0] || '';
var cutIndex = optionIndex(ezfc_functions.get_value_from(4359, true, false, { return_value: 'index' }));
var difficultyRaw = ezfc_functions.get_value_from(4360, true)[0];
var difficultyIndex = optionIndex(ezfc_functions.get_value_from(4360, true, false, { return_value: 'index' }));
var lenCut = numFrom(ezfc_functions.get_value_from(4361, false));
var applicationId = ezfc_functions.get_value_from(4362, true)[0] || '';
var applicationIndex = optionIndex(ezfc_functions.get_value_from(4362, true, false, { return_value: 'index' }));
var isDoubleApplication = ezfc_functions.get_value_from(4363, false) == 1;
var color = ezfc_functions.get_value_from(4365, true)[0] || '4+0';
var colorIndex = optionIndex(ezfc_functions.get_value_from(4365, true, false, { return_value: 'index' }));
var resolutionRaw = ezfc_functions.get_value_from(4366, true)[0];
var resolutionIndex = optionIndex(ezfc_functions.get_value_from(4366, true, false, { return_value: 'index' }));
var laminatId = ezfc_functions.get_value_from(4367, true)[0] || 'No';
var laminatIndex = optionIndex(ezfc_functions.get_value_from(4367, true, false, { return_value: 'index' }));
var edgeId = ezfc_functions.get_value_from(4368, true)[0] || 'isCutEdge';
var edgeIndex = optionIndex(ezfc_functions.get_value_from(4368, true, false, { return_value: 'index' }));
var appMaterialId = ezfc_functions.get_value_from(4370, true)[0] || '';
var appMaterialIndex = optionIndex(ezfc_functions.get_value_from(4370, true, false, { return_value: 'index' }));
var appW = numFrom(ezfc_functions.get_value_from(4371, true));
var appH = numFrom(ezfc_functions.get_value_from(4372, true));
var appColors = numFrom(ezfc_functions.get_value_from(4373, false)) || 1;
var appSizeItem = numFrom(ezfc_functions.get_value_from(4376, false));
var appDensityRaw = ezfc_functions.get_value_from(4377, true, true);
var appDensity = Number(String(appDensityRaw == null ? '' : appDensityRaw).replace('%', '').replace(',', '.'));
if (isNaN(appDensity)) appDensity = 0;
var appDensityFactor = numFrom(ezfc_functions.get_value_from(4377));
var appDifficultyRaw = ezfc_functions.get_value_from(4378, true)[0];
var appDifficultyNum = Number(appDifficultyRaw);
var appDifficulty = (appDifficultyRaw === '' || appDifficultyRaw == null || isNaN(appDifficultyNum)) ? 1 : appDifficultyNum;
var appDifficultyIndex = optionIndex(ezfc_functions.get_value_from(4378, true, false, { return_value: 'index' }));
var bgMaterialId = ezfc_functions.get_value_from(4379, true)[0] || '';
var bgMaterialIndex = optionIndex(ezfc_functions.get_value_from(4379, true, false, { return_value: 'index' }));
var bgEdgeId = ezfc_functions.get_value_from(4380, true)[0] || 'isCutEdge';
var bgEdgeIndex = optionIndex(ezfc_functions.get_value_from(4380, true, false, { return_value: 'index' }));
var hasShaft = ezfc_functions.get_value_from(4382, true) == 'true';
var shaftLen = numFrom(ezfc_functions.get_value_from(4383, true)) || 1;
var hasAdhesiveLayer = ezfc_functions.get_value_from(4384, false) == 1;
// 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
var modeRaw = ezfc_functions.get_value_from(4399, true)[0];
var modeNum = Number(modeRaw);
var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

insaincalc.syncUrl({
    numN: qty,
    numW: width,
    numH: height,
    dpdMaterial: materialIndex,
    rdoMaterial: materialModeIndex,
    dpdTypeCut: typeCutIndex,
    dpdCut: cutIndex,
    dpdDifficulty: difficultyIndex,
    numLenCut: lenCut,
    dpdApplication: applicationIndex,
    ckbDoubleApplication: isDoubleApplication ? 0 : '',
    dpdColor: colorIndex,
    dpdResolution: resolutionIndex,
    dpdRollWideLaminat: laminatIndex,
    dpdEdge: edgeIndex,
    dpdApplicationMaterial: appMaterialIndex,
    numApplicationW: appW,
    numApplicationH: appH,
    numFilm: appColors,
    numSizeItem: appSizeItem,
    numDensity: appDensity,
    dpdFilmDifficulty: appDifficultyIndex,
    dpdBackgroudMaterial: bgMaterialIndex,
    dpdBackroundEdge: bgEdgeIndex,
    ckbShaft: hasShaft ? 0 : '',
    numLengthShaft: shaftLen,
    chkAdhesiveLayer: hasAdhesiveLayer ? 0 : '',
    rdoModeProduction: mode
});

var params = {
    quantity: Number(qty) || 1,
    width: width,
    height: height,
    material_id: String(materialId),
    material_mode: String(materialMode),
    mode: mode
};

if (String(cutId) === 'isCutManual') {
    params.is_cut_manual = 'KeencutEvolutionE2';
} else if (String(cutId) === 'isCutManualMetal') {
    params.is_cut_manual_metal = 'AccusheadPro12';
} else if (String(cutId) === 'isCutLaser') {
    var sizeItem = Math.min(width, height);
    var difficultyNum = Number(difficultyRaw);
    if (String(difficultyRaw) === 'isLenCut') {
        params.is_cut_laser = {
            size_item: sizeItem,
            density: 0,
            difficulty: 1,
            len_cut: lenCut
        };
    } else {
        params.is_cut_laser = {
            size_item: sizeItem,
            density: 0,
            difficulty: isNaN(difficultyNum) ? 1 : difficultyNum,
            len_cut: 0
        };
    }
}

if (String(applicationId) === 'isUVPrint') {
    var resNum = Number(resolutionRaw);
    params.is_uv_print = {
        printer_id: 'PrintUV',
        resolution: isNaN(resNum) ? 1 : resNum,
        surface: 'plain',
        color: String(color || '4+0'),
        double_application: isDoubleApplication
    };
} else if (String(applicationId) === 'isECOPrint') {
    params.is_print = {
        printer_id: 'Technojet160ECO',
        double_application: isDoubleApplication,
        is_edge: String(edgeId || 'isCutEdge'),
        is_lamination: Boolean(laminatId && String(laminatId) !== 'No')
    };
} else if (String(applicationId) === 'isLatexPrint') {
    params.is_print = {
        printer_id: 'HPLatex335',
        double_application: isDoubleApplication,
        is_edge: String(edgeId || 'isCutEdge'),
        is_lamination: false
    };
} else if (String(applicationId) === 'isFilm') {
    params.is_film = {
        material_id: String(appMaterialId || ''),
        size: [appW > 0 ? appW : width, appH > 0 ? appH : height],
        size_item: appSizeItem > 0 ? appSizeItem : (appW > 0 ? appW : width),
        density: appDensityFactor,
        difficulty: appDifficulty,
        color: appColors,
        double_application: isDoubleApplication
    };
} else if (String(applicationId) === 'isSublimation') {
    params.is_sublimation = true;
}

if (bgMaterialId && String(bgMaterialId) !== '0') {
    params.is_background_film = {
        material_id: String(bgMaterialId),
        is_edge: String(bgEdgeId || 'isCutEdge'),
        double_application: isDoubleApplication
    };
}

insaincalc.calcApi('tablets', params).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
/* /form */
}
