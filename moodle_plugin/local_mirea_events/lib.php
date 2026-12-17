<?php
defined('MOODLE_INTERNAL') || die();

function local_mirea_events_before_footer() {
    global $USER, $DB, $PAGE;

    // Не показываем неавторизованным гостям
    if (!isloggedinы() || isguestuser()) {
        return;
    }

    // Определяем роль пользователя в Moodle
    $role = 'student';
    if (is_siteadmin($USER->id)) {
        $role = 'organizer';
    } elseif ($DB->record_exists_sql(
        "SELECT 1 FROM {role_assignments} ra
         JOIN {role} r ON r.id = ra.roleid
         WHERE ra.userid = ? AND r.shortname IN ('editingteacher', 'teacher')",
        [$USER->id]
    )) {
        $role = 'teacher';
    }

    // Формируем payload профиля из глобального объекта $USER
    $payload = json_encode([
        'moodle_user_id' => (int)$USER->id,
        'full_name'      => fullname($USER),
        'email'          => $USER->email,
        'group'          => $USER->department ?? '', // Шифр учебной группы из профиля СДО
        'role'           => $role,
        'exp'            => time() + 300 // Токен живёт 5 минут (защита от перехвата)
    ], JSON_UNESCAPED_UNICODE);

    // Подписываем токен секретным ключом (HMAC-SHA256)
    $secret = get_config('local_mirea_events', 'jwt_secret');
    $header = rtrim(strtr(base64_encode('{"alg":"HS256","typ":"JWT"}'), '+/', '-_'), '=');
    $body   = rtrim(strtr(base64_encode($payload), '+/', '-_'), '=');
    $sig    = rtrim(strtr(base64_encode(hash_hmac('sha256', "$header.$body", $secret, true)), '+/', '-_'), '=');
    $jwt    = "$header.$body.$sig";

    // Передаём подписанный токен во Vue-модуль
    $PAGE->requires->js_init_code("window.MIREA_EVENTS_TOKEN = '$jwt';");
}
