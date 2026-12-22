// What the characters say. Every list is [English, Swedish].
export const CAST = {
  goldie: { color: '#ff8a1f', name: ['Professor Goldie', 'Professor Guldis'], about: ['A goldfish with a doctorate in Forgetting. Remembers up to four seconds.', 'En guldfisk som disputerat i glömska. Minns i upp till fyra sekunder.'] },
  gnorman: { color: '#d92626', name: ['Gnorman the Gnome', 'Tomten Torsten'], about: ['Garden gnome. Has stood in one place for 40 years and still gets lost.', 'Trädgårdstomte. Har stått på samma ställe i 40 år och går ändå vilse.'] },
  karin: { color: '#d9741e', name: ['Kaffe-Karin', 'Kaffe-Karin'], about: ['Runs the café on nine lives and eleven espressos.', 'Driver kaféet på nio liv och elva espresso.'] },
  gunvor: { color: '#a046c8', name: ['Granny Gunvor', 'Farmor Gunvor'], about: ['Forgets your birthday. Never forgets a card. Or a grudge.', 'Glömmer din födelsedag. Glömmer aldrig ett kort. Eller en oförrätt.'] },
  dennis: { color: '#6a3ae0', name: ['Disco Dennis', 'Disco-Dennis'], about: ['The slowest sloth on the dance floor, the fastest mind in the club.', 'Dansgolvets långsammaste sengångare med klubbens snabbaste hjärna.'] },
  ella: { color: '#5a6ab0', name: ['Ella Phant', 'Elle Fant'], about: ['She remembers everything. EVERYTHING. Also what you did in 2009.', 'Hon minns allt. ALLT. Också det du gjorde 2009.'] },
};

export const LINES = {
  goldie: {
    start: [['Welcome, welcome! Who are you? Who am I?', 'Välkommen, välkommen! Vem är du? Vem är jag?'], ['I have prepared for this! I forgot how.', 'Jag har förberett mig! Jag har glömt hur.'], ['Ah, a new castle! No. The same castle.', 'Åh, ett nytt slott! Nej. Samma slott.']],
    match: [['A pair! I meant to do that. Probably.', 'Ett par! Det var meningen. Troligen.'], ['Science! Or luck. Science is mostly luck.', 'Vetenskap! Eller tur. Vetenskap är mest tur.'], ['Blub! That is Latin for “ha!”', 'Blubb! Det är latin för ”ha!”']],
    miss: [['I have never seen that card before in my life.', 'Det kortet har jag aldrig sett i hela mitt liv.'], ['What were we playing? Chess?', 'Vad var det vi spelade? Schack?'], ['One lap round the bowl and it was gone.', 'Ett varv runt skålen, så var det borta.']],
    good: [['Bravo! You get a gold star. I ate it.', 'Bravo! Du får en guldstjärna. Jag åt upp den.'], ['Extraordinary! Write that down, I will not.', 'Enastående! Skriv ner det, för det gör inte jag.']],
    bad: [['Do not worry. I have already forgotten it.', 'Oroa dig inte. Jag har redan glömt det.'], ['That was wrong with great confidence!', 'Det där var fel med stort självförtroende!']],
    win: [['I won? I WON! What did I win?', 'Vann jag? JAG VANN! Vad vann jag?']],
    lose: [['Congratulations, whoever you are!', 'Grattis, vem du nu är!']],
  },
  gnorman: {
    start: [['I came in here for something. Was it you?', 'Jag gick in hit för att hämta något. Var det du?'], ['Mind the lawn. And the cards. And the lawn.', 'Akta gräsmattan. Och korten. Och gräsmattan.']],
    match: [['Found them! They were under my hat.', 'Hittade dem! De låg under luvan.'], ['Ho ho! Wrong season. Still: ho ho!', 'Ho ho! Fel årstid. Men ändå: ho ho!']],
    miss: [['Somebody moved it. It was the snail.', 'Någon har flyttat det. Det var snigeln.'], ['Bearded, but not wiser.', 'Skäggig, men inte klokare.'], ['In my day all cards were the same. Much easier.', 'På min tid var alla kort likadana. Mycket enklare.']],
    good: [['Well weeded!', 'Snyggt rensat!'], ['You have green fingers. Wash them.', 'Du har gröna fingrar. Tvätta dem.']],
    bad: [['Even my wheelbarrow saw that one.', 'Till och med min skottkärra såg den.'], ['Plant it, water it, try again in spring.', 'Plantera, vattna och försök igen i vår.']],
    win: [['Victory! I shall stand very still to celebrate.', 'Seger! Jag firar med att stå väldigt stilla.']],
    lose: [['I let you win. I think. Where am I?', 'Jag lät dig vinna. Tror jag. Var är jag?']],
  },
  karin: {
    start: [['Coffee first. Then I destroy you.', 'Kaffe först. Sedan krossar jag dig.'], ['Welcome to the café. The milk is personal.', 'Välkommen till kaféet. Mjölken är personlig.']],
    match: [['Purr-fect. I am not sorry.', 'Mjau-velous. Jag ber inte om ursäkt.'], ['Two of the same, like my espressos.', 'Två likadana, precis som mina espresso.'], ['Fresh from the oven!', 'Nybakat!']],
    miss: [['I blinked. Cats do that. It is love.', 'Jag blinkade. Katter gör det. Det är kärlek.'], ['I pushed it off the table on purpose.', 'Jag knuffade ner det från bordet med flit.']],
    good: [['That deserves a bun.', 'Det där är värt en bulle.'], ['Meow! I mean: wow!', 'Mjau! Jag menar: wow!']],
    bad: [['Decaf, was it?', 'Var det koffeinfritt, eller?'], ['The mouse in the kitchen plays better.', 'Musen i köket spelar bättre.']],
    win: [['The bill, please. For you, that is.', 'Notan, tack. Till dig, alltså.']],
    lose: [['Fine. You may pet me. Twice.', 'Nåja. Du får klappa mig. Två gånger.']],
  },
  gunvor: {
    start: [['Sit up straight, dear. This will hurt.', 'Sitt rakt, gullet. Det här kommer att kännas.'], ['Have you eaten? You cannot lose on an empty stomach.', 'Har du ätit? Man kan inte förlora på tom mage.']],
    match: [['Granny remembers.', 'Farmor minns.'], ['That one was hiding behind the raggmunk.', 'Den gömde sig bakom raggmunken.'], ['Knit one, pearl one, take two.', 'En rät, en avig, två par.']],
    miss: [['I had the wrong glasses on. Both pairs.', 'Jag hade fel glasögon. Båda paren.'], ['Fiddlesticks!', 'Attans bananer!']],
    good: [['Clever! You take after me.', 'Duktigt! Du brås på mig.'], ['There. Have a boiled sweet from 1974.', 'Så ja. Ta en karamell från 1974.']],
    bad: [['Oh, bless your heart.', 'Åh, lilla vännen.'], ['We do not talk about that one, dear.', 'Den där pratar vi inte om, gullet.']],
    win: [['Granny wins. Now do the dishes.', 'Farmor vann. Nu tar du disken.']],
    lose: [['I am so proud I could cheat.', 'Jag är så stolt att jag kunde fuska.']],
  },
  dennis: {
    start: [['Heeeey… let us… boogie… soon…', 'Tjeeena… nu ska vi… svänga loss… snart…'], ['I was born ready. It took eleven months.', 'Jag föddes redo. Det tog elva månader.']],
    match: [['Stayin’… awake…', 'Jag håller mig… vaken…'], ['Smooth. Like me. Like butter. Like slow butter.', 'Mjukt. Som jag. Som smör. Som långsamt smör.']],
    miss: [['My hair was in the way.', 'Håret var i vägen.'], ['Zzz… what? Oh. No.', 'Zzz… va? Jaha. Nej.']],
    good: [['Groovy… moves… friend…', 'Grymma… moves… kompis…'], ['I would clap, but it is Tuesday.', 'Jag skulle klappa, men det är ju tisdag.']],
    bad: [['Easy, tiger. Be a sloth.', 'Lugn, tigern. Var en sengångare.'], ['Even I had time to see that one.', 'Till och med jag hann se den.']],
    win: [['Slow and steady… wins the… zzz…', 'Långsamt men säkert… vinner… zzz…']],
    lose: [['You win. I will react tomorrow.', 'Du vann. Jag reagerar i morgon.']],
  },
  ella: {
    start: [['I remember you. You were two cards behind.', 'Jag minns dig. Du låg två kort efter.'], ['An elephant never forgets. A phone bill, however…', 'En elefant glömmer aldrig. Telefonräkningen däremot…']],
    match: [['Third row, second from the left, 14:07 today.', 'Tredje raden, tvåa från vänster, 14.07 i dag.'], ['Peanuts!', 'Rena jordnötterna!'], ['It is all in my notebook. And in my ears.', 'Allt står i mitt block. Och i öronen.']],
    miss: [['I did that so you would feel better.', 'Jag gjorde det för att du skulle må bättre.'], ['Impossible. The card forgot.', 'Omöjligt. Det var kortet som glömde.']],
    good: [['Noted. Page 4 012.', 'Noterat. Sidan 4 012.'], ['Hm! There is a brain under that hat.', 'Hm! Det finns en hjärna under den hatten.']],
    bad: [['I will remember that. For ever.', 'Det där kommer jag att minnas. För evigt.'], ['The trunk says no.', 'Snabeln säger nej.']],
    win: [['As I predicted in 1998.', 'Precis som jag förutsade 1998.']],
    lose: [['I shall… remember… this…', 'Detta… ska jag… minnas…']],
  },
};

// Loading and idle nonsense on the title screen.
export const TIPS = [
  ['Tip: the cards do not move. Unless they do.', 'Tips: korten flyttar sig inte. Utom när de gör det.'],
  ['Now with 100 % more things to forget.', 'Nu med 100 % mer att glömma.'],
  ['You have played this before. Probably.', 'Du har spelat det här förut. Troligen.'],
  ['Doctors recommend memory games, but have forgotten why.', 'Läkare rekommenderar memory men har glömt varför.'],
  ['Did you lock the front door?', 'Låste du ytterdörren?'],
  ['No goldfish were enrolled against their will.', 'Ingen guldfisk har rekryterats mot sin vilja.'],
  ['Where are your keys? Exactly.', 'Var är nycklarna? Just det.'],
  ['The elephant sees you.', 'Elefanten ser dig.'],
  ['Say the names out loud. It helps, and it worries your family.', 'Säg namnen högt. Det hjälper, och oroar familjen.'],
  ['This tip has been forgotten.', 'Det här tipset har glömts bort.'],
];

// Subtitles of the films: [from second, to second, who, English, Swedish].
export const FILMS = {
  intro: [
    [0.9, 2.7, 'goldie', 'Welcome to… to… what is this place called?', 'Välkommen till… till… vad heter det här stället?'],
    [2.8, 3.95, 'goldie', 'It was on the tip of my fin…', 'Jag hade det på fenan…'],
    [4.3, 5.8, 'karin', 'Gnorman! The usual?', 'Torsten! Det vanliga?'],
    [5.9, 7.9, 'gnorman', 'Yes! … Who is Gnorman?', 'Ja tack! … Vem är Torsten?'],
    [8.2, 11.3, 'dennis', 'I forgot… how to… stop dancing…', 'Jag har glömt… hur man… slutar dansa…'],
    [11.7, 13.5, 'ella', 'I remember everything. Everything!', 'Jag minns allt. Allt!'],
    [13.6, 14.9, 'ella', '… Did I leave the stove on?', '… Stängde jag av spisen?'],
    [16.6, 18.9, 'all', 'NoMemory! The game you will never… eh…', 'NoMemory! Spelet du aldrig… öh…'],
  ],
  win: [[0.3, 3.8, 'karin', 'Hooray! You remembered!', 'Hurra! Du kom ihåg!']],
  lose: [[0.3, 1.9, 'gnorman', 'What was it we had to do?', 'Vad var det vi skulle göra?'], [2, 3.9, 'ella', 'Lose, apparently. Well done!', 'Förlora, tydligen. Bra jobbat!']],
  finale: [[0.4, 3.8, 'goldie', 'You finished the whole Tour of Forgetting!', 'Du har klarat hela Glömsketurnén!'], [4.3, 7.8, 'gunvor', 'And who gets to do the dishes? Exactly.', 'Och vem får ta disken? Just det.'], [8.4, 11.8, 'all', 'Thank you! See you again for the first time!', 'Tack! Vi ses igen för första gången!']],
};
