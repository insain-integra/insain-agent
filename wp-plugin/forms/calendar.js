// Форма 50 CalcCalendarQuarterly, форма 52 CalcCalendarFlip и форма 66 CalcCalendarTable.
// Развилка: ckbColor есть только у формы 66, dpdEdge — только у формы 52.
// Id копии и боевой не сравниваем.
// Плейсхолдеры только {{numN}}: dpdEdge, dpdMaterial и ckbColor есть не на всех формах,
// чужой плейсхолдер ezFC заменяет весь расчёт на return 0.
// Первый аргумент __form_id__: с null селектор по имени не видит поле этой формы.
var isTable = ezfc_functions.get_element_id_by_name(__form_id__, 'ckbColor');
var isFlip = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdEdge');
if (isTable) {
/* form 66 */
    // Id полей — боевой формы 66. Материал основы и цвет блока не выбираются.
    var qty = {{numN}};
    var calendarId = ezfc_functions.get_value_from(2663, true)[0];
    var sizeIndex = ezfc_functions.get_value_from(2663, true, false, { return_value: 'index' })[0];
    var blockId = ezfc_functions.get_value_from(2666, true)[0];
    var blockIndex = ezfc_functions.get_value_from(2666, true, false, { return_value: 'index' })[0];
    var materialId = ezfc_functions.get_value_from(2667, true)[0];
    var materialIndex = ezfc_functions.get_value_from(2667, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(2668, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(2668, true, false, { return_value: 'index' })[0];
    // Галка «Печать на основе»: data-value 4+0. Снятая — цвет основы 0+0, как в боевом cjsCalc.
    var colorOn = ezfc_functions.get_value_from(2687, true)[0] == '4+0';
    var color = colorOn ? '4+0' : '0+0';
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // На форме 66 в радио только 1 («стандарт») и 2 («быстрее»).
    var modeRaw = ezfc_functions.get_value_from(2682, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        dpdSize: sizeIndex,
        ckbColor: colorOn ? 0 : '',
        dpdCoverLaminat: laminatIndex,
        dpdBlock: blockIndex,
        dpdMaterial: materialIndex,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        calendar_type: 'desk',
        calendar_id: calendarId,
        block_id: blockId,
        top_material_id: 'PaperCoated300M',
        top_color: color,
        block_material_id: materialId,
        bottom_color: '4+0',
        mode: mode
    };
    if (laminatId && String(laminatId) !== '0') {
        params.top_lamination_id = laminatId;
    }
/* /form */
} else if (isFlip) {
/* form 52 */
    var qty = {{numN}};
    var sizeRaw = ezfc_functions.get_value_from(2156, true)[0];
    var sizeIndex = ezfc_functions.get_value_from(2156, true, false, { return_value: 'index' })[0];
    // Значение dpdSize — «ширина, высота» в мм, например «297,420».
    var sizeParts = String(sizeRaw == null ? '' : sizeRaw).split(',');
    var width = parseInt(sizeParts[0], 10);
    var height = parseInt(sizeParts.length > 1 ? sizeParts[1] : '', 10);
    var edge = ezfc_functions.get_value_from(2686, true)[0];
    var edgeIndex = ezfc_functions.get_value_from(2686, true, false, { return_value: 'index' })[0];
    var blockId = ezfc_functions.get_value_from(2160, true)[0];
    var blockIndex = ezfc_functions.get_value_from(2160, true, false, { return_value: 'index' })[0];
    var materialId = ezfc_functions.get_value_from(2179, true)[0];
    var materialIndex = ezfc_functions.get_value_from(2179, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(2161, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(2161, true, false, { return_value: 'index' })[0];
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    var modeRaw = ezfc_functions.get_value_from(2175, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        dpdSize: sizeIndex,
        dpdEdge: edgeIndex,
        dpdBlock: blockIndex,
        dpdMaterial: materialIndex,
        dpdCoverLaminat: laminatIndex,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        calendar_type: 'flip',
        width: width,
        height: height,
        edge: edge || 'short',
        block_id: blockId,
        block_material_id: materialId,
        mode: mode
    };
    if (laminatId && String(laminatId) !== '0') {
        params.is_lamination = laminatId;
    }
/* /form */
} else {
/* form 50 */
    // Id полей — боевой формы 50. Материал и цветность не выбираются: PaperCoated300M и 4+0.
    var qty = {{numN}};
    var sizeId = ezfc_functions.get_value_from(2050, true)[0];
    var sizeIndex = ezfc_functions.get_value_from(2050, true, false, { return_value: 'index' })[0];
    var fieldId = ezfc_functions.get_value_from(2055, true)[0];
    var fieldIndex = ezfc_functions.get_value_from(2055, true, false, { return_value: 'index' })[0];
    var blockSuffix = ezfc_functions.get_value_from(2056, true)[0];
    var blockIndex = ezfc_functions.get_value_from(2056, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(2057, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(2057, true, false, { return_value: 'index' })[0];
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // На форме 50 в радио только 1 и 2.
    var modeRaw = ezfc_functions.get_value_from(2082, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    var calendarId = 'Quarterly' + String(sizeId == null ? '' : sizeId) + String(fieldId == null ? '' : fieldId);
    var blockId = String(sizeId == null ? '' : sizeId) + String(blockSuffix == null ? '' : blockSuffix);

    insaincalc.syncUrl({
        numN: qty,
        dpdSize: sizeIndex,
        dpdField: fieldIndex,
        dpdBlock: blockIndex,
        dpdCoverLaminat: laminatIndex,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        calendar_type: 'quarterly',
        calendar_id: calendarId,
        block_id: blockId,
        top_material_id: 'PaperCoated300M',
        top_color: '4+0',
        bottom_material_id: 'PaperCoated300M',
        bottom_color: '4+0',
        mode: mode
    };
    if (laminatId) {
        params.top_lamination_id = laminatId;
        params.bottom_lamination_id = laminatId;
    }
/* /form */
}

insaincalc.calcApi('calendar', params).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
