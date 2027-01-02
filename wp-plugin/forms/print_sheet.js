// Форма 96 CalcPrint, элемент cjsCalc (3607). Id полей — боевой формы 96: 3588, 3590, 3591, 3592, 3593.
// Форма 107 CalcCards — второй набор в этом же файле (3952, 3953, 3954, 3955, 3976, 3957, 3958, 3959, 3960, 3961).
// Развилка по имени dpdLaminat: его нет у формы 96. Id копии и боевой 107 различаются, по ним не ветвимся.
// Плейсхолдер numCrease в файле нельзя: на форме 107 поля нет, и ezFC заменяет весь расчёт на return 0.
// Первый аргумент __form_id__: с null селектор по data-elementname чувствителен к регистру (в DOM dpdlaminat) и возвращает false.
var isCards = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdLaminat');
if (isCards) {
/* form 107 */
    var qty = {{numN}};
    var formatRaw = ezfc_functions.get_value_from(3952, true);
    var formatIndex = ezfc_functions.get_value_from(3952, true, false, { return_value: 'index' })[0];
    // Значение dpdFormat — «ширина, высота» в мм, например «90,50».
    var formatParts = String(formatRaw == null ? '' : formatRaw).split(',');
    var width = parseInt(formatParts[0], 10);
    var height = parseInt(formatParts.length > 1 ? formatParts[1] : '', 10);
    var color = ezfc_functions.get_value_from(3953, true)[0];
    var colorIndex = ezfc_functions.get_value_from(3953, true, false, { return_value: 'index' })[0];
    var materialId = ezfc_functions.get_value_from(3954, true)[0];
    var materialIndex = ezfc_functions.get_value_from(3954, true, false, { return_value: 'index' })[0];
    var laminatId = ezfc_functions.get_value_from(3955, true)[0];
    var laminatIndex = ezfc_functions.get_value_from(3955, true, false, { return_value: 'index' })[0];
    // Боевой cjsCalc формы 107 всегда считает с полями 2 мм и интервалом 4. Галочки «без полей» нет.
    var margins = [2, 2, 2, 2];
    var interval = 4;
    // Чекбокс: get_value_from → [true]/0/'true'; без [0], как в боевом cjsCalc.
    var isNumber = ezfc_functions.get_value_from(3957, true) == 'true';
    var isBarcode = ezfc_functions.get_value_from(3958, true) == 'true';
    var isVariables = ezfc_functions.get_value_from(3959, true) == 'true';
    var isRounding = ezfc_functions.get_value_from(3960, true) == 'true';
    var isHole = ezfc_functions.get_value_from(3961, true) == 'true';
    var numHole = {{numHole}};
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    // У формы 107 в радио только 1 и 2; пустое всё равно не превращаем нулём в единицу через ||.
    var modeRaw = ezfc_functions.get_value_from(3976, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        dpdFormat: formatIndex,
        dpdColor: colorIndex,
        dpdMaterial: materialIndex,
        dpdLaminat: laminatIndex,
        ckbNumber: isNumber ? 0 : '',
        ckbBarcode: isBarcode ? 0 : '',
        ckbVariables: isVariables ? 0 : '',
        ckbRounding: isRounding ? 0 : '',
        ckbHole: isHole ? 0 : '',
        numHole: numHole,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        width: width,
        height: height,
        color: color,
        margins: margins,
        interval: interval,
        material_id: materialId,
        mode: mode,
        option_numbering: isNumber,
        option_barcode: isBarcode,
        option_variable_data: isVariables,
        option_rounding: isRounding,
        holes_per_item: isHole ? (Number(numHole) || 0) : 0
    };
    if (laminatId && String(laminatId) !== '0') {
        params.lamination_id = laminatId;
    }
/* /form */
} else {
/* form 96 */
    var qty = {{numN}};
    var formatRaw = ezfc_functions.get_value_from(3588, true);
    var formatIndex = ezfc_functions.get_value_from(3588, true, false, { return_value: 'index' })[0];
    // Значение dpdFormat — «ширина, высота» в мм, например «297,210». Свой размер — «0».
    var formatParts = String(formatRaw == null ? '' : formatRaw).split(',');
    var width = parseInt(formatParts[0], 10);
    var height = parseInt(formatParts.length > 1 ? formatParts[1] : '', 10);
    var customWRaw = ezfc_functions.get_value_from(3590, true);
    var customHRaw = ezfc_functions.get_value_from(3591, true);
    var customW = Number(String(customWRaw == null ? '' : customWRaw).replace(',', '.'));
    var customH = Number(String(customHRaw == null ? '' : customHRaw).replace(',', '.'));
    if (!width) {
        width = customW;
        height = customH;
    }
    var color = ezfc_functions.get_value_from(3592, true)[0];
    var colorIndex = ezfc_functions.get_value_from(3592, true, false, { return_value: 'index' })[0];
    var materialId = ezfc_functions.get_value_from(3593, true)[0];
    var materialIndex = ezfc_functions.get_value_from(3593, true, false, { return_value: 'index' })[0];
    // Снятая галка — вылеты 2 мм и интервал 4 мм, как в боевом cjsCalc. Включённая — без полей принтера.
    var isMargins = ezfc_functions.get_value_from(3589, false) == 1;
    var margins = isMargins ? -1 : [2, 2, 2, 2];
    var interval = isMargins ? 0 : 4;
    var laminatRaw = ezfc_functions.get_value_from(3594, false);
    var laminatNum = Number(laminatRaw);
    var laminat = (laminatRaw === '' || laminatRaw == null || isNaN(laminatNum)) ? 0 : laminatNum;
    var rollId = ezfc_functions.get_value_from(3595, true)[0];
    var rollIndex = ezfc_functions.get_value_from(3595, true, false, { return_value: 'index' })[0];
    var packId = ezfc_functions.get_value_from(3596, true)[0];
    var packIndex = ezfc_functions.get_value_from(3596, true, false, { return_value: 'index' })[0];
    var laminatId = '';
    if (laminat == 1) {
        laminatId = rollId;
    } else if (laminat == 2) {
        laminatId = packId;
    }
    // Чекбокс: get_value_from → [true]/0/'true'; без [0], как в боевом cjsCalc.
    var isNumber = ezfc_functions.get_value_from(3598, true) == 'true';
    var isBarcode = ezfc_functions.get_value_from(3599, true) == 'true';
    var isVariables = ezfc_functions.get_value_from(3600, true) == 'true';
    var isRounding = ezfc_functions.get_value_from(3601, true) == 'true';
    var isCrease = ezfc_functions.get_value_from(3602, true) == 'true';
    var isHole = ezfc_functions.get_value_from(3604, true) == 'true';
    var numCrease = ezfc_functions.get_value_from(3603);
    var numHole = {{numHole}};
    // 0 — «дешевле». Пустое поле → 1; ноль нельзя отбрасывать через ||.
    var modeRaw = ezfc_functions.get_value_from(3621, true)[0];
    var modeNum = Number(modeRaw);
    var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

    insaincalc.syncUrl({
        numN: qty,
        dpdFormat: formatIndex,
        numW: customW,
        numH: customH,
        // Чекбокс: GET_check=index; включён → индекс единственной опции 0; выключен → '' (удалить).
        ckbMargin: isMargins ? 0 : '',
        dpdColor: colorIndex,
        dpdMaterial: materialIndex,
        rdoLaminat: laminat,
        dpdRollLaminat: rollIndex,
        dpdPackLaminat: packIndex,
        ckbNumber: isNumber ? 0 : '',
        ckbBarcode: isBarcode ? 0 : '',
        ckbVariables: isVariables ? 0 : '',
        ckbRounding: isRounding ? 0 : '',
        ckbCrease: isCrease ? 0 : '',
        numCrease: numCrease,
        ckbHole: isHole ? 0 : '',
        numHole: numHole,
        rdoModeProduction: mode
    });

    var params = {
        quantity: Number(qty) || 1,
        width: width,
        height: height,
        color: color,
        margins: margins,
        interval: interval,
        material_id: materialId,
        mode: mode,
        option_numbering: isNumber,
        option_barcode: isBarcode,
        option_variable_data: isVariables,
        option_rounding: isRounding,
        holes_per_item: isHole ? (Number(numHole) || 0) : 0,
        crease_lines_per_item: isCrease ? (Number(numCrease) || 0) : 0
    };
    if (laminatId && String(laminatId) !== '0') {
        params.lamination_id = laminatId;
    }
/* /form */
}

insaincalc.calcApi('print_sheet', params).then(function (calcCost) {
    insaincalc.showResult(calcCost, qty, __form_id__);
}).catch(function (err) {
    insaincalc.showError(err, __form_id__);
});
