import asyncio
import random
import uuid

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# Banco com 300 verdades e 300 desafios.
VERDADES = [
    "Qual foi a maior mentira que você já contou?",
    "Você já fingiu gostar de alguém?",
    "Você já se apaixonou por alguém que não deveria?",
    "Qual foi a maior vergonha que você já passou?",
    "Você já ficou com alguém e se arrependeu depois?",
    "Você já teve vontade de beijar alguém deste grupo?",
    "Qual foi a coisa mais ousada que você já fez?",
    "Você já sentiu ciúmes de alguém sem ter nada com essa pessoa?",
    "Você já stalkeou alguém por várias horas?",
    "Você já mandou mensagem e se arrependeu imediatamente?",
    "Você já ficou com duas pessoas que se conheciam?",
    "Qual foi a maior loucura que você já fez por amor?",
    "Você já traiu alguém ou foi cúmplice de uma traição?",
    "Você já foi a segunda opção de alguém?",
    "Você já teve um relacionamento escondido?",
    "Qual é o seu maior segredo?",
    "Você já teve interesse em alguém comprometido?",
    "Você já beijou alguém só por diversão?",
    "Você já ficou com alguém do seu grupo de amigos?",
    "Qual foi a pior desculpa que você já inventou para fugir de um encontro?",
    "Você já mentiu sobre quantas pessoas beijou?",
    "Você já teve uma paixão por alguém muito mais velho?",
    "Você já ficou com alguém só para esquecer outra pessoa?",
    "Você já se arrependeu de ter terminado um relacionamento?",
    "Você já voltou com alguém sabendo que não daria certo?",
    "Qual característica faz você perder o interesse em alguém?",
    "Você prefere tomar a iniciativa ou ser conquistado?",
    "Você já teve um crush em alguém que está aqui?",
    "Qual foi a mensagem mais comprometedora que você já recebeu?",
    "Você já apagou uma conversa para ninguém descobrir?",
    "Você já sentiu atração por alguém que dizia não gostar?",
    "Você já beijou alguém cujo nome nem lembrava?",
    "Você já teve um encontro que foi um desastre?",
    "Você já fingiu estar ocupado para não falar com alguém?",
    "Você já deu esperança para alguém sem ter interesse?",
    "Você já ficou com alguém escondido dos seus amigos?",
    "Qual foi a maior decepção amorosa que você já teve?",
    "Você já teve vontade de voltar com um ex?",
    "Você já comparou duas pessoas com quem ficou?",
    "Você já teve um relacionamento apenas pela aparência?",
    "Você já enviou uma foto íntima?",
    "Você já recebeu uma foto íntima sem pedir?",
    "Você já teve uma conversa picante com alguém deste grupo?",
    "Você já teve um sonho íntimo com alguém conhecido?",
    "Qual é a coisa mais atraente em uma pessoa?",
    "Você prefere beijo demorado ou beijo intenso?",
    "Você já teve vontade de beijar alguém proibido?",
    "Você já ficou com alguém e escondeu isso de outra pessoa?",
    "Você já teve uma amizade que virou atração?",
    "Você já se envolveu com alguém sabendo que daria confusão?",
    "Você já teve ciúmes de um amigo?",
    "Você já mentiu dizendo que estava solteiro?",
    "Você já ficou com alguém por vingança?",
    "Você já se arrependeu de uma ficada na mesma noite?",
    "Você já teve um caso que ninguém sabe?",
    "Você já beijou mais de uma pessoa na mesma festa?",
    "Você já teve vontade de beijar alguém comprometido?",
    "Você já ficou com alguém que seu amigo também queria?",
    "Você já escondeu um relacionamento da família?",
    "Você já teve uma paixão platônica por anos?",
    "Qual foi a maior loucura que você já fez em uma festa?",
    "Você já beijou alguém por causa de uma aposta?",
    "Você já ficou com alguém só para provocar ciúmes?",
    "Você já teve uma conversa que não gostaria que seu parceiro visse?",
    "Você já sentiu atração por alguém do trabalho ou estudo?",
    "Você já teve vontade de terminar um relacionamento por outra pessoa?",
    "Você já mentiu sobre onde estava para alguém?",
    "Você já teve um encontro secreto?",
    "Você já se envolveu com duas pessoas ao mesmo tempo?",
    "Você já teve um amor não correspondido?",
    "Você já foi rejeitado por alguém de quem gostava muito?",
    "Você já rejeitou alguém e depois se arrependeu?",
    "Você já ficou com alguém só pela curiosidade?",
    "Você já teve uma amizade colorida?",
    "Você já teve vontade de beijar um amigo próximo?",
    "Você já beijou alguém e depois fingiu que nada aconteceu?",
    "Você já teve uma fantasia que nunca contou a ninguém?",
    "Você já teve curiosidade de experimentar algo diferente na intimidade?",
    "Você já mentiu dizendo que teve uma experiência que nunca teve?",
    "Você já teve uma experiência íntima em um lugar inusitado?",
    "Você já foi descoberto em uma situação comprometedora?",
    "Você já teve vontade de mandar mensagem para um ex de madrugada?",
    "Você já procurou o perfil de alguém usando uma conta falsa?",
    "Você já ficou com alguém que conheceu pela internet?",
    "Você já se apaixonou por alguém que nunca encontrou pessoalmente?",
    "Você já teve uma conversa íntima com um desconhecido?",
    "Você já se arrependeu de confiar um segredo a alguém?",
    "Você já contou um segredo que prometeu guardar?",
    "Você já falou mal de alguém deste grupo?",
    "Quem deste grupo você acha mais atraente?",
    "Quem deste grupo você gostaria de conhecer melhor?",
    "Quem deste grupo você acha que esconde mais segredos?",
    "Quem deste grupo você acha que seria mais provável de trair?",
    "Quem deste grupo você escolheria para um encontro?",
    "Você já teve inveja de um amigo?",
    "Você já sentiu atração por alguém que era apenas amigo?",
    "Você já fingiu não conhecer alguém em público?",
    "Você já teve vontade de beijar alguém só de olhar?",
    "Qual foi a maior ousadia que você já teve coragem de fazer?",
    "Qual pergunta você teria medo de responder neste jogo?",
    "Você já beijou alguém e depois descobriu algo que mudou sua opinião?",
    "Você já teve interesse em duas pessoas ao mesmo tempo?",
    "Você já escondeu de alguém que estava conversando com outra pessoa?",
    "Você já ficou com alguém só porque estava carente?",
    "Você já teve vontade de terminar, mas ficou com medo de ficar sozinho?",
    "Você já sentiu saudade de alguém que te fez muito mal?",
    "Você já teve um relacionamento que seus amigos não aprovavam?",
    "Você já ficou com alguém apenas para esquecer um ex?",
    "Você já teve uma recaída com alguém do passado?",
    "Você já ficou com alguém sabendo que outra pessoa gostava dela?",
    "Você já teve vontade de confessar uma traição?",
    "Você já perdoou algo que jurou que nunca perdoaria?",
    "Você já escondeu uma ficada do seu melhor amigo?",
    "Você já teve uma paixão por alguém da família de um amigo?",
    "Você já sentiu atração por alguém que conheceu há poucos minutos?",
    "Você já ficou com alguém no primeiro encontro?",
    "Você já teve um encontro que terminou de forma inesperada?",
    "Você já inventou uma história para impressionar alguém?",
    "Você já fingiu estar apaixonado para conseguir alguma coisa?",
    "Você já ficou com alguém só porque a pessoa insistiu muito?",
    "Você já teve vergonha de apresentar alguém com quem estava ficando?",
    "Você já teve um relacionamento que ninguém da sua família sabia?",
    "Você já teve vontade de olhar o celular de alguém escondido?",
    "Você já olhou conversas de outra pessoa sem autorização?",
    "Você já apagou mensagens para evitar uma briga?",
    "Você já escondeu uma curtida ou comentário de alguém?",
    "Você já sentiu ciúmes de uma curtida nas redes sociais?",
    "Você já criou uma conta falsa para acompanhar alguém?",
    "Você já ficou esperando alguém visualizar seu story?",
    "Você já postou algo só para uma pessoa específica ver?",
    "Você já mandou indireta esperando que alguém entendesse?",
    "Você já deixou alguém no vácuo de propósito?",
    "Você já respondeu uma mensagem só por educação?",
    "Você já fingiu não ver uma mensagem porque não queria responder?",
    "Você já se arrependeu de ter ficado com alguém do seu círculo de amigos?",
    "Você já teve vontade de ficar com o ex de um amigo?",
    "Você já ficou com alguém que seu amigo já tinha ficado?",
    "Você já teve uma amizade que terminou por causa de uma pessoa?",
    "Você já mentiu para proteger alguém que gostava?",
    "Você já contou uma mentira para não magoar alguém?",
    "Você já teve medo de assumir seus sentimentos?",
    "Você já chorou escondido por alguém?",
    "Você já teve dificuldade para esquecer uma pessoa?",
    "Você já comparou seu relacionamento com o de outra pessoa?",
    "Você já teve vontade de saber com quem seu ex está atualmente?",
    "Você já sentiu ciúmes de alguém mesmo depois do término?",
    "Você já voltou a conversar com alguém só porque estava entediado?",
    "Você já teve uma ficada que durou muito mais do que deveria?",
    "Você já ficou com alguém que conheceu em uma festa?",
    "Você já teve uma experiência romântica em um lugar público?",
    "Você já beijou alguém em uma situação em que não podia?",
    "Você já teve uma paixão por alguém que era seu professor ou chefe?",
    "Você já teve curiosidade de ficar com alguém do mesmo sexo?",
    "Você já teve uma fantasia romântica que nunca contou?",
    "Você já teve uma experiência íntima da qual se arrependeu?",
    "Você já teve vontade de experimentar algo novo na intimidade, mas não teve coragem?",
    "Você já fingiu gostar de algo na intimidade para agradar alguém?",
    "Você já teve vergonha de falar sobre seus desejos?",
    "Você já teve uma conversa picante enquanto estava em um relacionamento?",
    "Você já recebeu uma mensagem ousada de alguém inesperado?",
    "Você já enviou uma mensagem ousada para a pessoa errada?",
    "Você já teve medo de alguém descobrir uma conversa sua?",
    "Você já teve um segredo que poderia causar uma grande discussão?",
    "Você já guardou um segredo por muitos anos?",
    "Você já descobriu uma mentira e fingiu que não sabia?",
    "Você já confrontou alguém por ciúmes?",
    "Você já teve vontade de se vingar de alguém que te magoou?",
    "Você já fez alguém sentir ciúmes de propósito?",
    "Você já terminou uma relação por mensagem?",
    "Você já foi bloqueado por alguém de quem gostava?",
    "Você já bloqueou alguém e depois desbloqueou para olhar o perfil?",
    "Você já procurou um ex depois de beber?",
    "Você já teve uma recaída depois de jurar que tinha superado alguém?",
    "Você já ficou com alguém que não era seu tipo?",
    "Você já teve atração por alguém que seus amigos achavam estranho?",
    "Você já se interessou por alguém por causa da voz?",
    "Você já se apaixonou pelo jeito de alguém falar?",
    "Você já teve um crush em alguém que está participando deste jogo?",
    "Você já escolheria alguém deste grupo para passar uma noite romântica?",
    "Você já teve vontade de beijar duas pessoas do mesmo grupo?",
    "Você já escondeu de seu parceiro que alguém deu em cima de você?",
    "Você já deu abertura para alguém mesmo estando comprometido?",
    "Você já teve dúvidas sobre continuar um relacionamento?",
    "Você já ficou com alguém por pena?",
    "Você já teve dificuldade de dizer não para alguém?",
    "Você já se arrependeu de uma decisão tomada por impulso?",
    "Você já teve um segredo que nem seu melhor amigo conhece?",
    "Você já mentiu sobre seus sentimentos para não parecer vulnerável?",
    "Você já teve vontade de pedir desculpas, mas deixou o orgulho falar mais alto?",
    "Você já perdeu uma pessoa importante por não demonstrar o que sentia?",
    "Você já sentiu que era apenas uma opção na vida de alguém?",
    "Você já teve medo de ser trocado por outra pessoa?",
    "Você já desconfiou de uma traição e depois descobriu que estava certo?",
    "Você já perdoou uma mentira e descobriu outra depois?",
    "Você já teve vontade de revelar algo que sabe sobre alguém deste grupo?",
    "Qual foi a maior loucura que você faria por uma pessoa que ama?",
    "Se pudesse beijar uma pessoa deste grupo sem consequências, quem seria?",
    "Qual é uma coisa que você nunca admitiria em voz alta?",
    "Você já fingiu estar feliz por alguém enquanto sentia inveja?",
    "Você já teve vontade de abandonar tudo e começar uma vida nova?",
    "Você já mentiu para alguém sobre o motivo de um término?",
    "Você já se envolveu com alguém que sabia que não era uma boa pessoa?",
    "Você já teve uma paixão secreta por um amigo próximo?",
    "Você já beijou alguém e ficou pensando em outra pessoa?",
    "Você já teve vontade de fugir de um relacionamento?",
    "Você já escondeu uma ficada de alguém por medo de julgamento?",
    "Você já teve um relacionamento que começou com uma mentira?",
    "Você já teve vontade de procurar alguém que te bloqueou?",
    "Você já sentiu atração por alguém que acabou de conhecer?",
    "Você já teve uma conversa que mudaria seu relacionamento se fosse descoberta?",
    "Você já mentiu dizendo que não sentia mais nada por alguém?",
    "Você já teve vontade de beijar alguém durante uma conversa?",
    "Você já ficou com alguém e depois descobriu que a pessoa tinha namorado?",
    "Você já foi apaixonado por duas pessoas ao mesmo tempo?",
    "Você já teve uma relação escondida por vergonha?",
    "Você já se arrependeu de ter contado um segredo?",
    "Você já teve vontade de ficar com alguém só para provar que conseguiria?",
    "Você já teve uma experiência que nunca contaria para sua família?",
    "Você já teve ciúmes de alguém que não era seu parceiro?",
    "Você já sentiu atração por alguém que namorava um amigo?",
    "Você já teve vontade de mandar uma mensagem que poderia causar uma confusão?",
    "Você já ficou com alguém e depois fingiu que não conhecia a pessoa?",
    "Você já teve um encontro que terminou em uma situação constrangedora?",
    "Você já teve vontade de beijar alguém em uma festa e não teve coragem?",
    "Você já teve uma paixão por alguém que nunca percebeu?",
    "Você já teve uma ficada que precisou manter em segredo?",
    "Você já teve vontade de terminar uma relação por falta de intimidade?",
    "Você já ficou com alguém apenas pela aparência?",
    "Você já teve uma conversa íntima com alguém enquanto seu parceiro dormia?",
    "Você já sentiu vontade de experimentar uma relação aberta?",
    "Você já teve curiosidade de saber como seria ficar com alguém deste grupo?",
    "Você já teve uma fantasia envolvendo alguém conhecido?",
    "Você já mentiu sobre o número de pessoas com quem ficou?",
    "Você já teve uma experiência íntima em um lugar inesperado?",
    "Você já foi pego em uma mentira por alguém que gostava?",
    "Você já teve vontade de revelar uma traição que presenciou?",
    "Você já foi cúmplice de uma mentira em um relacionamento?",
    "Você já escondeu uma pessoa nas redes sociais para evitar perguntas?",
    "Você já teve vontade de ficar com alguém só para provocar outra pessoa?",
    "Você já se sentiu atraído por alguém que não suportava?",
    "Você já teve uma paixão por alguém que era comprometido?",
    "Você já teve vontade de beijar o namorado ou a namorada de alguém?",
    "Você já teve um segredo que poderia acabar com uma amizade?",
    "Você já falou que amava alguém sem realmente sentir isso?",
    "Você já teve medo de assumir quem realmente queria?",
    "Você já teve uma recaída com alguém que te fez sofrer?",
    "Você já ficou com alguém por pressão dos amigos?",
    "Você já teve vontade de apagar todas as suas redes sociais por causa de alguém?",
    "Você já se arrependeu de uma foto ou vídeo que enviou?",
    "Você já recebeu uma proposta inesperada de alguém?",
    "Você já teve vontade de ficar com alguém muito diferente do seu padrão?",
    "Você já teve uma experiência romântica que parecia cena de filme?",
    "Você já ficou com alguém e depois descobriu que a pessoa falava mal de você?",
    "Você já teve vontade de se declarar para alguém deste grupo?",
    "Você já teve uma amizade que escondia sentimentos amorosos?",
    "Você já se sentiu usado por alguém?",
    "Você já usou alguém para esquecer outra pessoa?",
    "Você já teve vontade de voltar para alguém só por saudade da intimidade?",
    "Você já teve uma conversa com alguém que deveria ter terminado antes?",
    "Você já escondeu que estava apaixonado por medo de rejeição?",
    "Você já teve um relacionamento por interesse?",
    "Você já ficou com alguém que seu melhor amigo não aprovava?",
    "Você já sentiu atração por alguém de quem falava mal?",
    "Você já teve vontade de beijar alguém durante uma brincadeira?",
    "Você já teve uma experiência íntima que foi muito diferente do esperado?",
    "Você já fingiu estar dormindo para evitar uma conversa?",
    "Você já teve vontade de descobrir o que alguém pensa sobre você?",
    "Você já teve um segredo que envolve alguém presente neste grupo?",
    "Você já teve uma conversa escondida com o ex de um amigo?",
    "Você já se arrependeu de ter confiado em alguém?",
    "Você já teve vontade de contar uma verdade que poderia machucar alguém?",
    "Você já ficou com alguém só para não sair sozinho de uma festa?",
    "Você já teve uma paixão por alguém que era seu melhor amigo?",
    "Você já teve vontade de experimentar algo novo em um relacionamento?",
    "Você já teve medo de ser descoberto em uma situação íntima?",
    "Você já teve uma atração inesperada por alguém que conheceu online?",
    "Você já teve vontade de beijar alguém depois de uma discussão?",
    "Você já se envolveu com alguém que tinha fama de não prestar?",
    "Você já teve uma conversa que começou inocente e ficou ousada?",
    "Você já teve vontade de ficar com alguém que está neste grupo?",
    "Você já teve uma história amorosa que ninguém acredita quando você conta?",
    "Você já teve vontade de terminar uma amizade por causa de ciúmes?",
    "Você já teve um relacionamento em que escondia partes da sua vida?",
    "Você já ficou com alguém e depois descobriu que tinha sido uma aposta?",
    "Você já teve vontade de mandar uma mensagem para alguém que não deveria?",
    "Você já teve uma experiência que considera seu maior segredo?",
    "Você já se apaixonou por alguém sem nunca ter beijado essa pessoa?",
    "Você já teve vontade de beijar alguém só para saber como seria?",
    "Você já teve ciúmes de uma pessoa que dizia não gostar?",
    "Você já escondeu de seu parceiro que encontrou um ex?",
    "Você já teve vontade de ficar com alguém durante um relacionamento?",
    "Você já teve uma história com alguém que ainda não terminou de verdade?",
    "Você já teve vergonha de contar para alguém com quem ficou?",
    "Você já teve vontade de revelar quem é seu crush secreto?",
    "Você já teve uma experiência que mudou sua opinião sobre relacionamentos?",
    "Você já teve vontade de fazer algo proibido só pela adrenalina?",
    "Você já teve um segredo que pretende levar para o túmulo?",
    "Qual foi a coisa mais inesperada que você já fez por atração?",
    "Qual é a verdade sobre você que ninguém aqui imagina?",
    "Você já fingiu não estar com ciúmes quando estava?"
]

DESAFIOS = [
    "Imite alguém deste grupo até alguém descobrir quem é.",
    "Cante o refrão de uma música como se estivesse chorando.",
    "Fale com sotaque diferente durante as próximas 3 rodadas.",
    "Declare seu amor por um objeto que esteja perto de você.",
    "Faça uma dança engraçada por 20 segundos.",
    "Imite um famoso e deixe o grupo adivinhar.",
    "Conte uma cantada ruim para alguém do grupo.",
    "Mande um áudio falando como se fosse um locutor de rádio.",
    "Fique 2 minutos sem usar a letra A.",
    "Faça uma declaração dramática para a câmera.",
    "Imite um bebê tentando pedir comida.",
    "Cante uma música como se fosse ópera.",
    "Fale uma frase romântica com a voz mais séria possível.",
    "Faça uma propaganda de um objeto que esteja ao seu lado.",
    "Imite alguém bravo tentando não rir.",
    "Conte uma história inventada como se fosse verdade.",
    "Faça uma pose de modelo e mantenha por 15 segundos.",
    "Fale seu nome ao contrário sem errar.",
    "Tente fazer o grupo rir em 30 segundos.",
    "Finja que está participando de um reality show e foi eliminado.",
    "Faça uma imitação de animal escolhida pelo grupo.",
    "Cante parabéns como se estivesse em um show de rock.",
    "Fale três elogios diferentes para a pessoa à sua direita.",
    "Faça uma declaração de casamento para uma almofada.",
    "Finja que está discutindo com seu próprio reflexo.",
    "Diga o alfabeto de trás para frente até onde conseguir.",
    "Fale durante uma rodada inteira como um personagem de desenho.",
    "Faça uma risada falsa por 15 segundos sem parar.",
    "Conte uma piada sem rir dela.",
    "Faça uma cena de novela mexicana.",
    "Finja que está dando uma entrevista depois de ganhar na loteria.",
    "Diga uma frase difícil três vezes rapidamente.",
    "Faça uma dança sem sair do lugar.",
    "Imite alguém tentando conquistar outra pessoa.",
    "Faça uma declaração apaixonada usando apenas três palavras.",
    "Finja que está vendendo um produto completamente inútil.",
    "Fale como um robô até sua próxima rodada.",
    "Faça uma cara de susto e mantenha por 10 segundos.",
    "Cante uma música infantil como se fosse uma música triste.",
    "Finja que está sendo perseguido por uma galinha.",
    "Faça uma imitação de apresentador de televisão.",
    "Diga uma cantada para a pessoa que o grupo escolher.",
    "Faça uma cena de ciúmes com uma cadeira.",
    "Finja que está recebendo um prêmio muito importante.",
    "Fale uma frase romântica com voz de vilão.",
    "Imite alguém tentando esconder que está apaixonado.",
    "Faça uma coreografia improvisada por 20 segundos.",
    "Diga cinco coisas que você faria se fosse milionário.",
    "Finja que está em uma ligação muito constrangedora.",
    "Faça uma declaração de amor para seu próprio celular.",
    "Fale como se estivesse narrando um jogo de futebol.",
    "Imite uma pessoa acordando depois de uma festa.",
    "Faça uma propaganda de você mesmo como se fosse um produto.",
    "Tente falar sem mostrar os dentes por 30 segundos.",
    "Conte até 20 usando uma voz diferente a cada número.",
    "Finja que está pedindo alguém em namoro pela primeira vez.",
    "Faça uma cena de despedida como se fosse embora para outro país.",
    "Imite um personagem de filme escolhido pelo grupo.",
    "Diga uma frase engraçada sem movimentar os lábios.",
    "Faça uma pose de super-herói e invente seu nome.",
    "Finja que está explicando uma descoberta científica absurda.",
    "Cante uma música escolhida pelo grupo.",
    "Faça uma imitação de alguém com muito sono.",
    "Diga uma frase como se estivesse dando uma bronca.",
    "Finja que está participando de um concurso de beleza.",
    "Faça uma dança de comemoração por 15 segundos.",
    "Tente convencer o grupo de que você é um extraterrestre.",
    "Imite alguém tentando paquerar de forma desastrosa.",
    "Fale uma frase em câmera lenta.",
    "Faça uma cena de filme de terror sozinho.",
    "Finja que está dando uma notícia urgente na televisão.",
    "Faça uma declaração de amor usando o nome de três comidas.",
    "Imite uma pessoa tentando mentir e sendo descoberta.",
    "Fale como se estivesse muito rico e esnobe.",
    "Faça uma imitação de um professor dando aula.",
    "Finja que está em um comercial de perfume.",
    "Diga uma frase com voz de criança e outra com voz de idoso.",
    "Faça uma cena de alguém vendo seu crush pela primeira vez.",
    "Tente fazer uma música usando o nome de alguém do grupo.",
    "Finja que está em uma entrevista de emprego muito estranha.",
    "Faça uma pose de estátua até alguém mandar parar.",
    "Imite alguém tentando dançar sem saber dançar.",
    "Conte uma história usando as palavras amor, batata e avião.",
    "Faça uma declaração dramática de término para um travesseiro.",
    "Fale como um narrador de documentário sobre sua própria vida.",
    "Finja que está tentando conquistar alguém por telefone.",
    "Faça uma imitação de alguém que acabou de ganhar um carro.",
    "Diga uma cantada usando o nome de quem está jogando.",
    "Faça uma dança como se ninguém estivesse olhando.",
    "Finja que está em um julgamento e precisa se defender.",
    "Imite alguém tentando cantar uma música em outro idioma.",
    "Fale por 30 segundos sem usar a palavra 'eu'.",
    "Faça uma cena de reencontro com um amor antigo.",
    "Finja que está contando uma fofoca muito importante.",
    "Faça uma propaganda de um chinelo como se fosse artigo de luxo.",
    "Diga três frases como se estivesse muito apaixonado.",
    "Imite um vilão explicando seu plano maligno.",
    "Faça uma cena de alguém tentando disfarçar o ciúme.",
    "Finja que está recebendo uma ligação do presidente.",
    "Escolha uma pessoa do grupo e faça um elogio bem criativo.",
    "Faça uma apresentação de dança como se estivesse em um palco.",
    "Diga uma frase dramática olhando diretamente para a câmera.",
    "Imite a pessoa que iniciou o jogo.",
    "Faça uma declaração de amor para a pessoa que o grupo escolher.",
    "Fale durante 30 segundos como se estivesse bêbado.",
    "Finja que está terminando um relacionamento por telefone.",
    "Faça uma dança sensual sem mostrar nada íntimo.",
    "Conte uma cantada tão ruim que faça todo mundo rir.",
    "Imite alguém tentando esconder uma traição em uma novela.",
    "Faça uma cena de alguém descobrindo uma mentira.",
    "Escolha alguém para receber um elogio bem ousado.",
    "Fale uma frase de conquista como se fosse um príncipe.",
    "Finja que está tentando seduzir uma câmera.",
    "Faça uma declaração de amor para o último objeto que tocou.",
    "Imite alguém que acabou de encontrar seu ex na rua.",
    "Cante uma música romântica olhando para a câmera.",
    "Finja que está em um encontro desastroso.",
    "Faça uma cena de ciúmes sem usar palavras.",
    "Diga uma frase de efeito como se fosse protagonista de filme.",
    "Imite alguém tentando disfarçar que está com vergonha.",
    "Faça uma entrevista imaginária com a pessoa que você escolher.",
    "Finja que está sendo entrevistado sobre sua vida amorosa.",
    "Faça uma cantada usando o nome de um animal.",
    "Fale como se estivesse muito bravo com uma mosca.",
    "Imite alguém tentando pedir desculpas depois de uma grande besteira.",
    "Faça uma cena de pedido de casamento exageradamente dramática.",
    "Diga uma frase romântica como se fosse um vilão apaixonado.",
    "Faça uma dança de 15 segundos com uma música imaginária.",
    "Finja que está em um clipe musical triste.",
    "Imite alguém tentando explicar uma mentira mal contada.",
    "Faça uma declaração de amor usando somente perguntas.",
    "Fale como se estivesse apresentando um programa de fofocas.",
    "Escolha alguém e faça uma cantada improvisada.",
    "Finja que está tentando convencer alguém a sair com você.",
    "Faça uma imitação de alguém que acabou de ver uma mensagem comprometedora.",
    "Cante o nome de alguém do grupo como se fosse uma música.",
    "Faça uma cena de reencontro com uma pessoa que não vê há 10 anos.",
    "Finja que está sendo expulso de um reality show.",
    "Fale uma frase provocante com a maior naturalidade possível.",
    "Imite alguém tentando conquistar uma pessoa muito difícil.",
    "Faça uma cena de novela em que você foi traído.",
    "Finja que está dando uma bronca em seu próprio coração.",
    "Faça uma declaração para alguém usando apenas emojis falados.",
    "Diga uma frase de duplo sentido sem rir.",
    "Imite alguém tentando paquerar em uma festa.",
    "Faça uma cena de alguém recebendo uma mensagem inesperada do ex.",
    "Finja que está explicando por que merece uma segunda chance.",
    "Faça uma dança como se tivesse acabado de ganhar na loteria.",
    "Diga uma frase como se estivesse em uma cena de despedida.",
    "Imite alguém que está tentando esconder que está apaixonado.",
    "Faça uma propaganda de um encontro romântico perfeito.",
    "Finja que está pedindo desculpas por uma traição fictícia.",
    "Diga uma cantada usando o nome de uma fruta.",
    "Faça uma cena de alguém sendo rejeitado e tentando manter a dignidade.",
    "Imite uma pessoa tentando mentir para o próprio parceiro.",
    "Finja que está em uma entrevista contando seu maior escândalo.",
    "Faça uma declaração de amor com voz de locutor esportivo.",
    "Diga três elogios diferentes para a pessoa que o grupo escolher.",
    "Faça uma cena de alguém descobrindo que está sendo observado.",
    "Imite alguém tentando conquistar uma pessoa pelo celular.",
    "Finja que está em um encontro com uma celebridade.",
    "Faça uma dança romântica sentado na cadeira.",
    "Conte uma história de amor completamente inventada.",
    "Diga uma frase como se estivesse confessando um segredo.",
    "Imite alguém tentando se explicar depois de ser pego no flagra.",
    "Faça uma cena de alguém recebendo uma declaração inesperada.",
    "Finja que está em uma ligação com seu amor secreto.",
    "Faça uma cantada usando o nome de uma cidade.",
    "Fale como se estivesse narrando uma cena romântica de filme.",
    "Imite alguém que está tentando disfarçar o nervosismo.",
    "Faça uma declaração de amor para uma pessoa imaginária.",
    "Finja que está dando conselhos amorosos para um amigo.",
    "Diga uma frase de conquista usando apenas palavras que começam com C.",
    "Faça uma cena de alguém tentando reconquistar o ex.",
    "Imite alguém que acabou de receber um fora.",
    "Finja que está apresentando seu novo namorado ou namorada ao grupo.",
    "Faça uma dança de comemoração como se tivesse sido escolhido para um encontro.",
    "Diga uma frase romântica com sotaque de outro país.",
    "Imite alguém tentando esconder uma paixão proibida.",
    "Faça uma cena de alguém descobrindo que seu crush está online.",
    "Finja que está gravando um pedido de desculpas para alguém.",
    "Faça uma declaração de amor em forma de rap.",
    "Diga uma cantada usando o nome de uma comida.",
    "Imite alguém tentando explicar por que sumiu por três dias.",
    "Faça uma cena de alguém recebendo uma notícia amorosa inesperada.",
    "Finja que está em um programa de namoro e precisa escolher alguém.",
    "Faça uma declaração dramática para a pessoa que você escolher.",
    "Diga uma frase como se estivesse tentando impressionar seus sogros.",
    "Imite alguém que acabou de descobrir uma fofoca sobre si mesmo.",
    "Faça uma cena de alguém tentando esconder uma mensagem no celular.",
    "Finja que está disputando o coração de alguém em uma novela.",
    "Faça uma dança engraçada enquanto canta uma música romântica.",
    "Diga uma frase de conquista como se estivesse em um filme antigo.",
    "Imite alguém tentando se declarar sem coragem.",
    "Faça uma cena de alguém que acabou de encontrar o amor da vida.",
    "Finja que está dando uma entrevista sobre seu primeiro beijo.",
    "Faça uma cantada usando o nome de um objeto que esteja perto.",
    "Diga uma frase como se estivesse fazendo uma confissão no tribunal.",
    "Imite alguém que está tentando esconder que está com ciúmes.",
    "Faça uma cena de despedida de um relacionamento fictício.",
    "Finja que está participando de um concurso de cantadas.",
    "Dê um beijo na bochecha de {alvo}.",
    "Dê um cheiro no cangote de {alvo}.",
    "Beije a mão de {alvo} como se estivesse em um filme romântico.",
    "Faça uma dança sensual para {alvo} durante 20 segundos.",
    "Sussurre uma cantada no ouvido de {alvo}.",
    "Dê um beijo na testa de {alvo}.",
    "Faça um striptease de brincadeira para {alvo}, sem precisar tirar nenhuma roupa.",
    "Escolha alguém para receber uma declaração bem provocante.",
    "Beije o pé de {alvo}, se a pessoa aceitar.",
    "Dê um beijo no pescoço de {alvo}, se a pessoa aceitar.",
    "Faça uma massagem nos ombros de {alvo} durante 20 segundos.",
    "Olhe nos olhos de {alvo} por 30 segundos sem rir.",
    "Dê um abraço demorado em {alvo}.",
    "Faça uma cantada bem ousada para {alvo}.",
    "Beije a ponta dos dedos de {alvo}.",
    "Dê um cheiro no cabelo de {alvo}.",
    "Dance coladinho com {alvo}, se ambos quiserem.",
    "Escolha alguém para receber um beijo na mão.",
    "Faça uma declaração de desejo para {alvo}, sem tocar na pessoa.",
    "Dê três beijinhos na bochecha de {alvo}.",
    "Faça uma pose provocante para a pessoa que você escolher.",
    "Imite como você conquistaria {alvo} em uma festa.",
    "Escolha alguém para fazer uma dança sensual para você.",
    "Dê um beijo no ombro de {alvo}, se a pessoa permitir.",
    "Fique de mãos dadas com {alvo} durante uma rodada.",
    "Faça uma serenata romântica para {alvo}.",
    "Escolha alguém e diga no ouvido dela uma frase que deixaria qualquer pessoa sem graça.",
    "Faça uma dança de pole dance imaginária durante 20 segundos.",
    "Dê um beijo na palma da mão de {alvo}.",
    "Faça uma declaração de amor olhando diretamente para {alvo}.",
    "Escolha alguém para trocar um beijo na bochecha.",
    "Faça uma imitação de como você beija.",
    "Mande um beijo pelo ar para três pessoas do grupo.",
    "Faça uma dança provocante usando uma cadeira.",
    "Escolha alguém para receber um abraço por trás, se aceitar.",
    "Diga para {alvo} o que você achou mais atraente nela.",
    "Faça uma cantada olhando fixamente para {alvo}.",
    "Beije o próprio braço como se estivesse em uma cena romântica.",
    "Escolha alguém para fazer uma disputa de olhares por 30 segundos.",
    "Dê um beijo na bochecha de quem você escolher.",
    "Faça um desfile sensual pelo ambiente.",
    "Imite uma cena de beijo de novela com uma pessoa imaginária.",
    "Escolha alguém para dançar uma música romântica com você.",
    "Dê um cheiro no cangote de quem você escolher, se houver consentimento.",
    "Faça uma declaração bem ousada para alguém do grupo.",
    "Escolha alguém para receber uma massagem nas mãos.",
    "Dê um beijo no pé de quem você escolher, se a pessoa aceitar.",
    "Faça uma dança de sedução para a câmera.",
    "Fale uma frase provocante para {alvo} sem rir.",
    "Escolha alguém para receber um beijo na testa.",
    "Faça uma cena de sedução usando apenas olhares.",
    "Dê um beijo no pescoço de quem você escolher, se ambos aceitarem.",
    "Faça um striptease teatral, sem tirar roupas, para quem você escolher.",
    "Escolha alguém para receber um elogio sobre sua aparência.",
    "Dê um abraço apertado em {alvo} por 15 segundos.",
    "Faça uma dança sensual enquanto {alvo} escolhe a música.",
    "Beije a mão de quem você escolher e faça uma declaração romântica.",
    "Escolha alguém para fazer uma batalha de dança com você.",
    "Diga para {alvo} qual seria seu encontro perfeito com essa pessoa.",
    "Faça uma pose de modelo sensual e deixe o grupo avaliar sua atuação.",
    "Escolha alguém para receber um beijo na bochecha com os olhos fechados.",
    "Faça uma massagem nos ombros de quem você escolher, se aceitar.",
    "Diga uma cantada que você teria vergonha de usar na vida real.",
    "Escolha alguém e faça uma declaração como se estivesse tentando conquistar essa pessoa.",
    "Faça uma dança romântica para {alvo}.",
    "Dê um beijo na testa de quem você escolher.",
    "Escolha alguém para ficar de mãos dadas com você durante 30 segundos.",
    "Faça uma cena de primeiro encontro com {alvo}.",
    "Diga qual parte do visual de {alvo} você mais gostou.",
    "Faça uma dança provocante por 30 segundos.",
    "Imite como você reagiria se {alvo} tentasse te beijar.",
    "Escolha alguém para fazer uma disputa de cantadas com você.",
    "Dê um beijo no próprio ombro e faça uma pose de galã ou diva.",
    "Faça uma declaração romântica usando a voz mais sedutora que conseguir.",
    "Escolha alguém para receber um carinho no cabelo.",
    "Diga para {alvo} uma qualidade que você considera irresistível.",
    "Faça uma cena de ciúmes porque {alvo} está conversando com outra pessoa.",
    "Escolha alguém para dançar juntinho por 15 segundos, se ambos quiserem.",
    "Dê um beijo na mão de {alvo} como se fosse um pedido de casamento.",
    "Faça uma dança sensual sem sair do lugar.",
    "Escolha alguém para receber uma cantada improvisada.",
    "Diga qual seria o apelido carinhoso que você daria para {alvo}.",
    "Faça uma cena de conquista como se estivesse em um filme.",
    "Escolha alguém para receber um abraço demorado.",
    "Dê um cheiro no cangote de quem você escolher, se a pessoa permitir.",
    "Faça uma declaração de amor para alguém usando apenas três frases.",
    "Escolha alguém para receber um beijo na bochecha.",
    "Faça uma dança de sedução com uma música escolhida pelo grupo.",
    "Diga para {alvo} qual seria sua primeira impressão ao conhecer essa pessoa.",
    "Escolha alguém para fazer uma pose romântica com você.",
    "Faça uma imitação de alguém tentando seduzir outra pessoa.",
    "Faça uma declaração provocante para a pessoa que você escolher.",
    "Faça uma dança sensual sentado em uma cadeira.",
    "Escolha alguém para fazer uma disputa de olhares sem rir.",
    "Dê um beijo na mão de quem você escolher.",
    "Faça uma cena de reencontro apaixonado com {alvo}.",
    "Faça uma cantada tão ousada que deixe o grupo surpreso.",
    "Tome um shot de bebida da sua preferência no local seguro escolhido por {alvo}; pode ser sem álcool.",
    "Beije o sovaco de {alvo}, somente se a pessoa concordar."
]


PARTIDAS = {}



def callback_da_partida_valido(partes, partida):
    """Confere se o botão pertence à partida e à rodada atualmente ativas."""
    if not partida or len(partes) != 5:
        return False

    try:
        rodada = int(partes[3])
    except (TypeError, ValueError):
        return False

    return (
        partes[2] == partida.get("id")
        and rodada == partida.get("rodada")
    )


def nome_usuario(user):
    return user.first_name or user.username or "Jogador"


def sortear_jogador(partida):
    jogadores = list(partida["jogadores"].values())
    if len(jogadores) < 2:
        return None

    anteriores = [
        jogador for jogador in jogadores
        if jogador["id"] != partida.get("ultimo_jogador")
    ]
    escolhido = random.choice(anteriores or jogadores)
    partida["ultimo_jogador"] = escolhido["id"]
    return escolhido


async def iniciar_rodada(bot, chat_id):
    partida = PARTIDAS.get(chat_id)
    if not partida or not partida["ativa"]:
        return

    jogador = sortear_jogador(partida)
    if not jogador:
        await bot.send_message(
            chat_id,
            "Não há participantes suficientes para continuar."
        )
        return

    partida["rodada"] += 1
    partida["jogador_atual"] = jogador["id"]
    partida["aguardando_escolha"] = True
    partida["aguardando_ok"] = False
    partida["desafio_atual"] = None

    botoes = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("❤️ VERDADE", callback_data=f"vdd|{chat_id}|{partida['id']}|{partida['rodada']}|verdade"),
            InlineKeyboardButton("😈 DESAFIO", callback_data=f"vdd|{chat_id}|{partida['id']}|{partida['rodada']}|desafio"),
        ]
    ])

    await bot.send_message(
        chat_id,
        f"🎲 É a sua vez, {jogador['nome']}!\n\nEscolha: verdade ou desafio?",
        reply_markup=botoes
    )


async def fechar_inscricoes(bot, chat_id, partida_original):
    try:
        await asyncio.sleep(30)

        # Confere se esta ainda é a mesma partida. Assim, um temporizador
        # antigo nunca consegue encerrar uma partida nova no mesmo grupo.
        if PARTIDAS.get(chat_id) is not partida_original:
            return
        if not partida_original or not partida_original["ativa"]:
            return

        partida = partida_original

        partida["inscricoes_abertas"] = False
        jogadores = list(partida["jogadores"].values())

        if len(jogadores) < 2:
            await bot.send_message(
                chat_id,
                "😕 Precisamos de pelo menos 2 participantes. Inicie outra partida com /vdd."
            )
            if PARTIDAS.get(chat_id) is partida_original:
                partida_original["ativa"] = False
                PARTIDAS.pop(chat_id, None)
            return

        lista = "\n".join(f"• {jogador['nome']}" for jogador in jogadores)
        await bot.send_message(
            chat_id,
            "🔒 INSCRIÇÕES ENCERRADAS!\n\n"
            f"Participantes:\n{lista}\n\n"
            "Que comecem os jogos! 😈"
        )
        await iniciar_rodada(bot, chat_id)

    finally:
        if PARTIDAS.get(chat_id) is partida_original:
            partida_original["task_inscricoes"] = None

async def vdd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id in PARTIDAS and PARTIDAS[chat_id]["ativa"]:
        await update.message.reply_text(
            "Já existe uma partida acontecendo neste grupo!"
        )
        return

    PARTIDAS[chat_id] = {
        "id": uuid.uuid4().hex[:10],
        "rodada": 0,
        "ativa": True,
        "dono": update.effective_user.id,
        "jogadores": {},
        "inscricoes_abertas": True,
        "jogador_atual": None,
        "ultimo_jogador": None,
        "aguardando_escolha": False,
        "aguardando_ok": False,
        "desafio_atual": None,
        "verdades_usadas": set(),
        "desafios_usados": set(),
        "task_inscricoes": None,
    }

    await update.message.reply_text(
        "🎭 VERDADE OU DESAFIO — MINDSHADE\n\n"
        "As inscrições estão abertas por 30 segundos!\n\n"
        "Digite /entrar para participar.\n"
        "Depois do sorteio, escolha entre VERDADE e DESAFIO.\n\n"
        "😈 Preparem-se!"
    )
    partida = PARTIDAS[chat_id]
    partida["task_inscricoes"] = asyncio.create_task(
        fechar_inscricoes(context.bot, chat_id, partida)
    )


def cancelar_partida(chat_id):
    """Encerra a partida do grupo e cancela o temporizador de inscrições."""
    partida = PARTIDAS.pop(chat_id, None)
    if not partida:
        return

    partida["ativa"] = False
    tarefa = partida.get("task_inscricoes")
    if tarefa and not tarefa.done() and tarefa is not asyncio.current_task():
        tarefa.cancel()



async def entrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user = update.effective_user
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        await update.message.reply_text("Não existe uma partida aberta. Use /vdd.")
        return

    if not partida["inscricoes_abertas"]:
        await update.message.reply_text("As inscrições já foram encerradas!")
        return

    if user.id in partida["jogadores"]:
        await update.message.reply_text("Você já está participando!")
        return

    partida["jogadores"][user.id] = {
        "id": user.id,
        "nome": nome_usuario(user)
    }
    await update.message.reply_text(f"✅ {nome_usuario(user)} entrou no jogo!")


async def escolher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    partes = query.data.split("|")
    if len(partes) != 5:
        await query.answer("Esse botão é antigo. Use os botões da rodada atual.", show_alert=True)
        return
    chat_id = int(partes[1])
    escolha = partes[4]
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        await query.answer("Essa partida já terminou.", show_alert=True)
        return

    if not callback_da_partida_valido(partes, partida):
        await query.answer("Esse botão pertence a uma rodada anterior.", show_alert=True)
        return

    if not partida["aguardando_escolha"]:
        await query.answer("Essa escolha já foi feita.", show_alert=True)
        return

    if query.from_user.id != partida["jogador_atual"]:
        await query.answer("Não é sua vez! Aguarde o sorteio.", show_alert=True)
        return

    jogador = partida["jogadores"][query.from_user.id]

    if escolha == "verdade":
        partida["aguardando_escolha"] = False
        disponiveis = [
            pergunta for pergunta in VERDADES
            if pergunta not in partida["verdades_usadas"]
        ]

        if not disponiveis:
            await query.answer()
            await query.message.reply_text(
                "As verdades acabaram nesta partida! Inicie outra para liberar todas novamente."
            )
            PARTIDAS.pop(chat_id, None)
            return

        pergunta = random.choice(disponiveis)
        partida["verdades_usadas"].add(pergunta)
        await query.answer()
        await query.message.reply_text(
            f"❤️ VERDADE!\n\n{jogador['nome']}, {pergunta}\n\n"
            "Responda no grupo. Quando terminar, alguém pode enviar /ok."
        )
        partida["aguardando_ok"] = True
        return

    if escolha == "desafio":
        disponiveis = [
            desafio for desafio in DESAFIOS
            if desafio not in partida["desafios_usados"]
        ]

        if not disponiveis:
            await query.answer()
            await query.message.reply_text(
                "Os desafios acabaram nesta partida! Inicie outra para liberar todos novamente."
            )
            PARTIDAS.pop(chat_id, None)
            return

        desafio = random.choice(disponiveis)
        partida["desafios_usados"].add(desafio)
        partida["desafio_atual"] = desafio
        partida["aguardando_escolha"] = False

        if "{alvo}" in desafio:
            botoes = InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "🎲 Sortear pessoa",
                    callback_data=f"alvo|{chat_id}|{partida['id']}|{partida['rodada']}|sortear"
                )],
                [InlineKeyboardButton(
                    "👆 Quero escolher",
                    callback_data=f"alvo|{chat_id}|{partida['id']}|{partida['rodada']}|escolher"
                )]
            ])
            await query.answer()
            await query.message.reply_text(
                f"😈 DESAFIO!\n\n{jogador['nome']}, "
                f"{desafio.replace('{alvo}', '___')}\n\n"
                "Quem vai participar? Você pode sortear ou escolher:",
                reply_markup=botoes
            )
            return

        await query.answer()
        await query.message.reply_text(
            f"😈 DESAFIO!\n\n{jogador['nome']}, {desafio}\n\n"
            "Quando terminar, alguém pode enviar /ok."
        )
        partida["aguardando_ok"] = True


async def escolher_alvo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    partes = query.data.split("|")
    if len(partes) != 5:
        await query.answer("Esse botão é antigo. Use os botões da rodada atual.", show_alert=True)
        return
    chat_id = int(partes[1])
    modo = partes[4]
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        await query.answer("Essa partida já terminou.", show_alert=True)
        return

    if not callback_da_partida_valido(partes, partida):
        await query.answer("Esse botão pertence a uma rodada anterior.", show_alert=True)
        return

    if query.from_user.id != partida["jogador_atual"]:
        await query.answer(
            "Somente quem está cumprindo o desafio pode escolher.",
            show_alert=True
        )
        return

    desafio = partida.get("desafio_atual")
    if not desafio:
        await query.answer("Não há desafio aguardando escolha.", show_alert=True)
        return

    jogador = partida["jogadores"][query.from_user.id]
    outros = [
        pessoa for pessoa in partida["jogadores"].values()
        if pessoa["id"] != jogador["id"]
    ]

    if not outros:
        await query.answer("Não há outro participante para escolher.", show_alert=True)
        return

    if modo == "sortear":
        alvo = random.choice(outros)
        await query.answer()
        await finalizar_desafio(query, partida, jogador, alvo)
        return

    botoes = [
        [InlineKeyboardButton(
            pessoa["nome"],
            callback_data=f"alvofinal|{chat_id}|{partida['id']}|{partida['rodada']}|{pessoa['id']}"
        )]
        for pessoa in outros
    ]
    await query.answer()
    await query.message.reply_text(
        "👆 Escolha quem vai participar do desafio:",
        reply_markup=InlineKeyboardMarkup(botoes)
    )


async def escolher_alvo_final(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    partes = query.data.split("|")
    if len(partes) != 5:
        await query.answer("Esse botão é antigo. Use os botões da rodada atual.", show_alert=True)
        return
    chat_id = int(partes[1])
    alvo_id = int(partes[4])
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        await query.answer("Essa partida já terminou.", show_alert=True)
        return

    if not callback_da_partida_valido(partes, partida):
        await query.answer("Esse botão pertence a uma rodada anterior.", show_alert=True)
        return

    if query.from_user.id != partida["jogador_atual"]:
        await query.answer(
            "Somente quem está cumprindo o desafio pode escolher.",
            show_alert=True
        )
        return

    jogador = partida["jogadores"][query.from_user.id]
    alvo = partida["jogadores"].get(alvo_id)

    if not alvo or alvo_id == jogador["id"]:
        await query.answer("Pessoa inválida.", show_alert=True)
        return

    await query.answer()
    await finalizar_desafio(query, partida, jogador, alvo)


async def finalizar_desafio(query, partida, jogador, alvo):
    desafio = partida["desafio_atual"].replace("{alvo}", alvo["nome"])
    partida["desafio_atual"] = None
    partida["aguardando_ok"] = True

    await query.message.reply_text(
        f"😈 DESAFIO!\n\n{jogador['nome']}, {desafio}\n\n"
        "Quando terminar, alguém pode enviar /ok. "
        "Qualquer participante pode recusar contato físico ou trocar o desafio."
    )


async def ok(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"] or not partida["aguardando_ok"]:
        return

    partida["aguardando_ok"] = False
    await update.message.reply_text(
        "✅ Rodada concluída! Sorteando o próximo..."
    )
    await iniciar_rodada(context.bot, chat_id)


async def parar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)

    if not partida:
        await update.message.reply_text("Não existe partida em andamento.")
        return

    if update.effective_user.id != partida["dono"]:
        await update.message.reply_text(
            "Somente quem iniciou a partida pode encerrá-la."
        )
        return

    cancelar_partida(chat_id)
    await update.message.reply_text(
        "🛑 Partida encerrada!\n\nObrigado por jogar Mindshade. 😈"
    )


def registrar(app: Application, registrar_inicio=True):
    grupo = filters.ChatType.GROUPS
    if registrar_inicio:
        app.add_handler(CommandHandler("vdd", vdd, filters=grupo))
    app.add_handler(CommandHandler("entrar", entrar, filters=grupo))
    app.add_handler(CommandHandler("ok", ok, filters=grupo))
    app.add_handler(CommandHandler("parar", parar, filters=grupo))
    app.add_handler(CallbackQueryHandler(escolher, pattern=r"^vdd\|"))
    app.add_handler(CallbackQueryHandler(escolher_alvo, pattern=r"^alvo\|"))
    app.add_handler(CallbackQueryHandler(escolher_alvo_final, pattern=r"^alvofinal\|"))
