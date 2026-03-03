# =========================================
# FINAL EDGE CASE TEST
# =========================================

scene start

set stage = "intro"
set counter = "0"

character "Система"
say "Запуск финального теста."

choice [
    "Перейти к сцене A" -> scene_a
    "Перейти к сцене B" -> scene_b
]

# -----------------------------------------

scene scene_a

character "A"
say "Ты в сцене A."

set stage = "A"

if stage == "A" -> scene_a_confirm

say "ЭТА СТРОКА НЕ ДОЛЖНА ПОЯВИТЬСЯ"

# -----------------------------------------

scene scene_a_confirm

character "Система"
say "Подтверждён переход в A."

choice [
    "Вернуться в начало" -> start
    "Перейти в финал A" -> ending_a
]

# -----------------------------------------

scene scene_b

character "B"
say "Ты в сцене B."

set stage = "B"

if stage == "wrong" -> broken_path
if stage == "B" -> scene_b_confirm

say "ЭТА СТРОКА ТОЖЕ НЕ ДОЛЖНА ПОЯВИТЬСЯ"

# -----------------------------------------

scene scene_b_confirm

character "Система"
say "Подтверждён переход в B."

set counter = "1"
set counter = "2"
set counter = "3"

choice [
    "Проверить переменную" -> variable_test
    "Завершить B" -> ending_b
]

# -----------------------------------------

scene variable_test

character "Система"
say "Проверяем значение counter."

if counter == "3" -> variable_ok
if counter == "2" -> variable_fail

say "ЕСЛИ ЭТО ВЫВЕЛОСЬ — IF НЕ СРАБОТАЛ"

# -----------------------------------------

scene variable_ok

character "Система"
say "Переменная работает корректно."

choice [
    "В финал" -> ending_secret
]

# -----------------------------------------

scene variable_fail

character "Система"
say "Ошибка обновления переменной."

# -----------------------------------------

scene ending_a

character "Финал"
say "ФИНАЛ A"

# -----------------------------------------

scene ending_b

character "Финал"
say "ФИНАЛ B"

# -----------------------------------------

scene ending_secret

character "Финал"
say "СЕКРЕТНЫЙ ФИНАЛ"