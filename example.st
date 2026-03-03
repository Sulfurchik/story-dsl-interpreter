scene start
set mood = "neutral"

character "Анна"
say "Привет!"

choice [
    "Как дела?" -> ask_mood
    "Пока" -> bye
]

scene ask_mood

set mood = "happy"
say "Теперь я счастлива!"
if mood == "happy" -> good

scene good
say "Отлично!"

scene bye
say "До встречи!"