// Форма 115 CalcCalendarQuarterly, форма 127 CalcCalendarFlip и форма 128 CalcCalendarTable.
// Развилка: ckbColor есть только у формы 128, dpdEdge — только у формы 127.
// Id копии и боевой не сравниваем.
// Плейсхолдеры только {{numN}}: dpdEdge, dpdMaterial и ckbColor есть не на всех формах,
// чужой плейсхолдер ezFC заменяет весь расчёт на return 0.
// Первый аргумент __form_id__: с null селектор по имени не видит поле этой формы.
var isTable = ezfc_functions.get_element_id_by_name(__form_id__, 'ckbColor');
var isFlip = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdEdge');
if (isTable) {
/* form 128 */
    // Id полей — боевой формы 128. Материал основы и цвет блока не выбираются.
    var qty = {{numN}};
    var calendarId = ezfc_functions.get_value_from(4643, true)[0];
    var sizeIndex = ezfc_functions.get_value_from(4643, true, false, { return_value: 'index' })[0];
    var blockId = ezfc_functions.get_value_from(4648, true)[0];
    var blockIndex = ezfc_functions.get_value_from(4648, true, false, { return_value: 'index' })[0];
    var materialId = ezfc_functions.get_value_from(4649, true)[0];
    var materialIndex = ezfc_functions.get_value_from(4649, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(4645, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(4645, true, false, { return_value: 'index' })[0];
    // Галка «Печать на основе»: data-value 4+0. Снятая — цвет основы 0+0, как в боевом cjsCalc.
    var colorOn = ezfc_functions.get_value_from(4644, true)[0] == '4+0';
    var color = colorOn ? '4+0' : '0+0';
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // На форме 128 в радио только 1 («стандарт») и 2 («быстрее»).
    var modeRaw = ezfc_functions.get_value_from(4663, true)[0];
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
/* form 127 */
    var qty = {{numN}};
    var sizeRaw = ezfc_functions.get_value_from(4615, true)[0];
    var sizeIndex = ezfc_functions.get_value_from(4615, true, false, { return_value: 'index' })[0];
    // Значение dpdSize — «ширина, высота» в мм, например «297,420».
    var sizeParts = String(sizeRaw == null ? '' : sizeRaw).split(',');
    var width = parseInt(sizeParts[0], 10);
    var height = parseInt(sizeParts.length > 1 ? sizeParts[1] : '', 10);
    var edge = ezfc_functions.get_value_from(4616, true)[0];
    var edgeIndex = ezfc_functions.get_value_from(4616, true, false, { return_value: 'index' })[0];
    var blockId = ezfc_functions.get_value_from(4619, true)[0];
    var blockIndex = ezfc_functions.get_value_from(4619, true, false, { return_value: 'index' })[0];
    var materialId = ezfc_functions.get_value_from(4620, true)[0];
    var materialIndex = ezfc_functions.get_value_from(4620, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(4621, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(4621, true, false, { return_value: 'index' })[0];
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    var modeRaw = ezfc_functions.get_value_from(4635, true)[0];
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
/* form 115 */
    // Id полей — боевой формы 115. Материал и цветность не выбираются: PaperCoated300M и 4+0.
    var qty = {{numN}};
    var sizeId = ezfc_functions.get_value_from(4219, true)[0];
    var sizeIndex = ezfc_functions.get_value_from(4219, true, false, { return_value: 'index' })[0];
    var fieldId = ezfc_functions.get_value_from(4220, true)[0];
    var fieldIndex = ezfc_functions.get_value_from(4220, true, false, { return_value: 'index' })[0];
    var blockSuffix = ezfc_functions.get_value_from(4223, true)[0];
    var blockIndex = ezfc_functions.get_value_from(4223, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(4224, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(4224, true, false, { return_value: 'index' })[0];
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // На форме 115 в радио только 1 и 2.
    var modeRaw = ezfc_functions.get_value_from(4238, true)[0];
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
