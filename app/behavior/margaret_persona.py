c=lambda t,trust,sig,*w:{"text":t,"trust":trust,"signal":sig,"words":list(w)}
STATE={"trust":20,"comfort":30,"anxiety":70,"frustration":40,"willingness":10}
PERSONA={"likes":"her garden, tea","dislikes":"being rushed","communication":"prefers polite questions","age":82,"backstory":"A retired primary school teacher, widowed, who loves her garden and recently moved into care.",
          "personality":"Proud, dry-witted, private.","boundaries":"No undressing or touching without permission.",
          "concerns":[c("The bathroom feels cold.",25,"open_question","cold","freez"),c("I am afraid of falling on the wet floor.",35,"empathy","fall","slip"),
                      c("I am embarrassed to be seen undressed.",45,"privacy","embarrass","undress")]}
OPENING="Good morning. If this is about the shower, the answer is no."
