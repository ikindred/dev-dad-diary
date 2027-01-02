"""Scene types for episode.json: the fixed JSON shape of each type and its validation.

validate(scene) returns a list of plain-language errors (empty = fine). build.py runs it before any voice is paid for.
The shapes (and one example each) are documented in README.md; template/index.html draws them. Limits on text length
exist so a line never wraps or overflows the 1080x1920 frame.

Beats: a key named "at" or ending in "At" is seconds from the scene start (a number) or a caption anchor such as
"c2" / "c2+0.35" (start of that scene's caption 2, plus seconds). Anchors are checked here against the caption count.
"""
import re

BEAT = re.compile(r"c(\d+)([+-]\d+(?:\.\d+)?)?")
SCENE_TYPES = ["hook", "day", "app", "cta", "list", "quote", "compare", "stat", "code", "steps", "chart", "chat", "title", "counter", "storybook", "payoff", "outro",
               "lockscreen", "nightlog", "toolrun", "stickies", "call", "voicenote",
               "fridge", "battery", "photochat", "mealboard", "receipt",
               "budgetbar",
               "povcard", "bagspread", "snapask", "packcheck", "nightmorning",
               "seesaw", "taskpile", "voicecup", "dutyboard", "sendshot",
               "memjar", "monthcal", "nightmic", "letterfold",
               "onehand", "armmic", "standup3", "callread",
               "askcard", "shirtspot", "splitflow", "facegrid", "flagstack", "refcard", "pediacard",
               "checkcry", "duskroom", "ruleof3", "cuebaby", "monthpath", "soothekit", "breakcard", "alertladder", "shelfrefs", "heartnote",
               "swirlhook", "feedscroll", "agegate", "swapcards", "lolacall", "pinboard", "stethnote",
               "hichook", "threadhead", "normalnote", "feedpause", "sourcescan", "flagsplit", "refclip", "armscard",
               "pagestuck", "cribside", "explain3", "quizcard",
               "pathook", "airbelly", "burphold", "burpclock", "bikelegs", "pediaalarm", "tickrefs", "wavebye",
               "aislewin", "listscraps", "doormic", "aislesort",
               "startlepov", "nightsearch", "moroname", "triggertiles", "fadecurve", "swaddlecheck", "stoplight", "stamprefs", "nightlight",
               "shiftq", "bothup", "couchmic", "shiftbar",
               "phonepeek", "qrbeam", "approvetap", "laptopawake",
               "packmyth", "cartnight", "shotpick", "unitrank",
               "nightfeed", "watchloop", "firstping", "okfirst",
               "lidshut", "repopick", "strollerwalk", "branchcard",
               "fridgenote", "lolabuzz", "walkmic", "sitsheet",
               "hotdraft", "sinkstack", "pastecalm", "tonedial",
               "deskpile", "micplan", "searchtabs", "datetrail", "qflip",
               "whovoice", "napdesk", "connplug", "scriptvoice", "hopcut",
               "minutedial", "matcry", "musclemap", "tummyclock", "trickgrid", "awakerule", "headcheck", "matrefs", "chesthug",
               "powdermyth", "balotbaby", "sweatpore", "rashmap", "coolkit", "skipshelf", "rashtiers", "sampayrefs", "breezecard",
               "diaperpeek", "changemat", "daystrip", "milkpair", "swatchfan", "alarmswatch", "wipesrefs", "cleancard",
               "vibelist", "shnscroll", "cablelink", "vibeprompt", "finetags",
               "stumphook", "cordworry", "airfold", "spongebath", "stumpdays", "navelalarm", "kitrefs", "navelcard",
               "toothmyth", "droolbib", "toothtime", "nocause", "gumsigns", "coolring", "toothalarm", "toothrefs", "smilecard",
               "zerodrop", "lolacup", "milkfill", "eggtummy", "scoopcheck", "sunswitch", "cupday", "wetalarm", "jugrefs", "bottlecard",
               "eyeq", "crossnap", "eyelearn", "foldpeek", "whycheck", "eyealarm", "eyerefs", "peekcard",
               "spotq", "chestnap", "skullmap", "pulsefeel", "spotclose", "domealarm", "bonnetrefs", "palmcard",
               "breathq", "cribwatch", "pausewave", "noisecheck", "calmcheck", "lungalarm", "mobilerefs", "breathcard",
               "flatq", "crownpat", "platemap", "pillowx", "turnweek", "tiltflag", "quiltrefs", "cuddlecard",
               "sabinila", "downup", "crymeter", "bigverdict", "cribbreak", "crytalk", "verdictrefs", "lolahug",
               "ulanq", "rainpane", "dropscope", "splashstamp", "sinksuds", "umbreltier", "puddlerefs", "payongcard",
               "bumpcount", "mirrorpeek", "twinbumps", "bumpclock", "dodont", "skinladder", "soaprefs", "kisscard",
               "flakepov", "towelhair", "capnamed", "softbrush", "nopickx", "hairgrow", "capflags", "combrefs", "brushcard",
               "tintq", "lolawindow", "bilidown", "lightlook", "sunnope", "feedclock", "tintflags", "lamprefs", "glowcard",
               "tihayaq", "cribnight", "posecards", "pipeslide", "barecrib", "roomnear", "rollboth", "sleeptiers", "moonrefs", "tihayacard",
               "dilaq", "dilapov", "dilavs", "dilawipe", "dilawhy", "dilamom", "dilatiers", "dilarefs", "dilacard",
               "tbiq", "tbiwhy", "tbicheck", "tbivs", "tbistamp", "tbido", "tbitier", "tbirefs", "tbicard",
               "tgtq", "tgtwhy", "tgtcheck", "tgthours", "tgtstamp", "tgtdo", "tgttier", "tgtrefs", "tgtcard",
               "algq", "algwhy", "algcheck", "algday", "algstamp", "algdo", "algtier", "algrefs", "algcard",
               "lmgq", "lmgwhy", "lmgcheck", "lmgfeel", "lmgstamp", "lmgdo", "lmgtier", "lmgrefs", "lmgcard",
               "skgq", "skgwhy", "skgcheck", "skgage", "skgstamp", "skgdo", "skgtier", "skgrefs", "skgcard",
               "sakq", "sakwhy", "sakcheck", "sakshield", "sakstamp", "sakdo", "saktier", "sakrefs", "sakcard",
               "tngq", "tngwhy", "tngcheck", "tngrisk", "tngstamp", "tnghold", "tngtier", "tngrefs", "tngcard",
               "cerq", "cerwhy", "cercheck", "cerrisk", "cerstamp", "cerdo", "certier", "cerrefs", "cercard",
               "sapatq", "sapatpov", "sapatcue", "sapatfeed", "sapatdiaper", "sapatweigh", "sapattiers", "sapatrefs", "sapatcard",
               "iriq", "iripov", "iriwhy", "iritest", "iriweek", "irihelp", "iritier", "irirefs", "iricard",
               "sldq", "sldpov", "sldage", "sldsigns", "sldvs", "sldfirst", "sldtier", "sldrefs", "sldcard",
               "dprq", "dprpov", "dprwhy", "dprsteps", "dprskip", "dprtier", "dprrefs", "dprcard",
               "kstq", "kstpov", "kstarms", "kstrear", "kstfit", "kstride", "ksttier", "kstrefs", "kstcard",
               "blnq", "blnpov", "blnvs", "blnwhy", "blnseat", "blncut", "blnready", "blntier", "blnrefs", "blncard",
               "heleq", "helepov", "helenorm", "helesteps", "helesame", "heledrowsy", "helesafe", "heletier", "helerefs", "helecard",
               "subq", "subpov", "subwhy", "subbawal", "subrules", "subbatt", "subtier", "subrefs", "subcard",
               "ngpq", "ngppov", "ngpgum", "ngpstart", "ngpsmear", "ngpday", "ngpbote", "ngptier", "ngprefs", "ngpcard",
               "duaq", "duapov", "duawhy", "duaflat", "duanot", "duamove", "duatier", "duarefs", "duacard",
               "hlgq", "hlgpov", "hlgwhy", "hlgnever", "hlgdo", "hlgafter", "hlgtier", "hlgrefs", "hlgcard",
               "balq", "balpov", "balname", "balvs", "balyear", "balother", "baltier", "balrefs", "balcard",
               "cluq", "clupov", "cluwhat", "clumilk", "clusign", "cluhelp", "clutier", "clurefs", "clucard",
               "ngitiq", "ngitipov", "ngititwo", "ngitiplay", "ngiticheck", "ngitikorek", "ngititier", "ngitirefs", "ngiticard",
               "puyatq", "puyatpov", "puyatwomb", "puyatsun", "puyatmoon", "puyatnap", "puyatweeks", "puyattier", "puyatrefs", "puyatcard",
               "layoq", "layopov", "layoage", "layowhy", "layopeek", "layobye", "layotier", "layorefs", "layocard",
               "paligoq", "pawisdad", "tubweek", "toptail", "elbowdip", "handstay", "tubtiers", "bubblerefs", "towelcard",
               "tsupq", "tsupcry", "tsupwhen", "tsupnap", "tsupfeed", "honeyx", "tsupsafe", "tsuptiers", "tsuprefs", "tsupcard",
               "kukoq", "kukonap", "wavehand", "trimtools", "naptrim", "tippress", "nailcal", "nailtiers", "clipperrefs", "kukocard",
               "tearq", "mutamorn", "ductmap", "cottonsteps", "swabmaybe", "ductyear", "eyetiers", "tissuerefs", "eyecard",
               "bigkisq", "pusodwhy", "holecheck", "closeyears", "bandstamp", "letbe", "bulgetier", "sashrefs", "pusodcard",
               "halikq", "halikwhy", "halikcheck", "halikheal", "halikstamp", "halikdo", "haliktier", "halikrefs", "halikcard",
               "wikaq", "wikawhy", "wikacheck", "wikawords", "wikastamp", "wikatalk", "wikatier", "wikarefs", "wikacard",
               "andq", "walkwhy", "walkcheck", "walkhazard", "walkstamp", "walkswap", "walktier", "wheelrefs", "walkcard",
               "twominds", "twosetup", "nightsend", "assignlist", "nightcheck",
               "mcardq", "linkonce", "brewsend", "optpick", "exportduo",
               "printpage", "capswitch", "bookprompt", "qaloop", "pdfdrop",
               "rcptfan", "snapstack", "sheetask", "cellgrid", "weekloop",
               "billq", "billprompt", "boardbuild", "pinhome", "wgtcatch",
               "askloop", "nlinkset", "famprompt", "pagebuild", "shareedit",
               "learnq", "waveicon", "tutorsay", "hushmode", "recapflip",
               "grabhand", "dayclock", "lidrule", "planbadge", "reviewgate",
               "retypestack", "remembernote", "nightask", "memtopics", "memoff",
               "tlclaim", "langpick", "kyramic", "hatilist", "micwave",
               "tabdoc", "gcflood", "docprompt", "tabfill", "linkshare",
               "qwcold", "qwswitch", "qwkeyhold", "qwspeak", "qwrules",
               "cpjam", "cpdash", "cpask", "cpdoc", "cppark",
               "scamq", "shotguard", "redask", "flagpins", "antiscam",
               "ctrfirst", "pdfpick", "clauseask", "pagecite", "askclient",
               "plkq", "plkwave", "plkplan", "plkstall", "plkleft",
               "kpq", "kpconn", "kpplug", "kpslash", "kpdocx",
               "pjq", "pjshelf", "pjrules", "pjnight", "pjcarry",
               "tiraq", "tirasnap", "tiraask", "tiramenu", "tirarules",
               "phxq", "phxapps", "phxalarm", "phxcards", "phxtips",
               "bshq", "bshask", "bshgrid", "bshnight", "bshtips",
               "wbdq", "wbdask", "wbdsort", "wbdtime", "wbdtips",
               "gcdq", "gcdlink", "gcdask", "gcdadd", "gcdtips",
               "lskq", "lskset", "lsktalk", "lskdoc", "lsktips",
               "inbq", "inblink", "inbask", "inbsend", "inbtips",
               "acdq", "acdadd", "acdask", "acdstep", "acdtips",
               "ulmq", "ulmset", "ulmask", "ulmtool", "ulmtips",
               "soloclick", "talkwave", "sheetsnap", "calslide", "circlehint", "holdup", "usagejar",
               "triblame", "tapgrid", "triphone"]
MAX_SCENES = 16  # the progress bar has one segment per scene; 16 still reads at 1080 wide

# Optional on every scene. Unset ones are filled by build.assign_looks so no two scenes of an episode share one
# (until a pool runs out), and the order shifts with the episode number so back-to-back episodes differ.
MOTIONS = {  # how the scene's headline and main elements come in
    "rise": "words and cards float up (calm, the classic look)",
    "pop": "words and cards spring in from small (playful, good for numbers)",
    "slide": "words and cards sweep in from the side (momentum, lists)",
    "mask": "words wipe up from behind a line, cards unfold from the top (clean, editorial)",
    "blur": "words and cards come into focus (soft, reflective)",
    "flip": "words and cards flip down on a hinge (snappy, reveals)",
    "type": "words appear like typing, cards step in (techy, code)",
    "drop": "words and cards drop in and settle (lively, app moments)",
}
TRANSITIONS = {  # how this scene replaces the one before it (the first scene just fades in)
    "fade": "crossfade", "push-up": "the new page pushes the old one up", "push-down": "the new page pushes the old one down",
    "zoom": "the old page zooms past, the new one settles in", "zoom-out": "the old page shrinks away, the new one lands from close up",
    "rise": "the old page lifts off, the new one rises in", "sweep": "a teal panel sweeps up across the cut",
}
BGS = {  # light decoration on the dotted paper, drifting slowly
    "plain": "just the dots", "rings": "big faint rings", "doodles": "small hand-drawn marks",
    "grid": "graph-paper lines", "blobs": "soft tinted circles", "tape": "washi-tape strips in the corners",
}

# Keys every scene of a type must have. The four original types are only checked for presence.
REQUIRED = {
    "triblame": ["ask", "who", "says"], "tapgrid": ["title", "btns"], "triphone": ["phones", "events"],
    "hook": ["headline", "command", "termAt", "typeAt"],
    "day": ["headline", "lanes", "sleep"],
    "app": ["headline", "name", "sub", "buttons", "taps", "parents", "parentsAt", "bubble"],
    "cta": ["headline", "sub", "small", "subAt", "smallAt"],
    "list": ["headline", "items"],
    "quote": ["quote", "by", "quoteAt", "byAt"],
    "compare": ["headline", "left", "right"],
    "stat": ["headline", "value", "label", "valueAt", "labelAt"],
    "code": ["headline", "lines", "linesAt"],
    "steps": ["headline", "steps"],
    "chart": ["headline", "bars"],
    "chat": ["prompt", "promptAt"],
    "title": ["lines"],
    "counter": ["label", "value"],
    "storybook": ["title", "lines"],
    "payoff": ["label", "value"],
    "outro": ["cards"],
    "lockscreen": ["time", "notes"],
    "nightlog": ["label", "from", "to", "marks"],
    "toolrun": ["ask", "tools"],
    "stickies": ["notes"],
    "call": ["label", "seconds", "people"],
    "voicenote": ["lines", "seconds"],
    "fridge": ["items"],
    "battery": ["people"],
    "photochat": ["photo", "prompt"],
    "mealboard": ["meals"],
    "receipt": ["items"],
    "budgetbar": ["cap", "parts"],
    "povcard": ["pov", "time"],
    "bagspread": ["items"],
    "snapask": ["photo", "prompt", "promptAt"],
    "packcheck": ["have", "missing"],
    "nightmorning": ["tonight", "morning"],
    "seesaw": ["line", "left", "right"],
    "taskpile": ["tasks"],
    "voicecup": ["said"],
    "dutyboard": ["left", "right"],
    "sendshot": ["to", "reply"],
    "memjar": ["line", "slips"],
    "monthcal": ["days", "marks"],
    "nightmic": ["lines"],
    "letterfold": ["greet", "lines", "sign"],
    "onehand": ["line", "typed"],
    "armmic": ["lines"],
    "standup3": ["rows"],
    "callread": ["lines", "look"],
    "askcard": ["ask", "left", "right"],
    "shirtspot": ["spot"],
    "splitflow": ["left", "right"],
    "facegrid": ["line", "faces"],
    "flagstack": ["flags"],
    "refcard": ["refs", "checked"],
    "pediacard": ["tag", "lines"],
    "checkcry": ["ask", "checks"],
    "duskroom": ["time"],
    "ruleof3": ["title", "tiles"],
    "cuebaby": ["line", "cues"],
    "monthpath": ["from", "to"],
    "soothekit": ["tools"],
    "breakcard": ["tag", "steps", "warn"],
    "alertladder": ["tiers"],
    "shelfrefs": ["books", "checked"],
    "heartnote": ["tag", "lines"],
    "swirlhook": ["ask"],
    "feedscroll": ["thumbs"],
    "agegate": ["gates"],
    "swapcards": ["cards"],
    "lolacall": ["name"],
    "pinboard": ["pins", "checked"],
    "stethnote": ["tag", "lines"],
    "hichook": ["ask"],
    "threadhead": [],
    "normalnote": ["items"],
    "feedpause": ["actions"],
    "sourcescan": ["names", "result"],
    "flagsplit": ["groups"],
    "refclip": ["refs", "checked"],
    "armscard": ["tag", "lines"],
    "pathook": ["ask"],
    "airbelly": ["cause"],
    "burphold": ["pose", "title", "chips"],
    "burpclock": ["cards"],
    "bikelegs": ["stamp", "chips"],
    "pediaalarm": ["label", "items"],
    "tickrefs": ["refs", "checked"],
    "wavebye": ["tag", "lines"],
    "pagestuck": ["line", "page", "days"],
    "cribside": ["prompt", "photo"],
    "explain3": ["points"],
    "quizcard": ["rounds"],
    "aislewin": ["line", "sections"],
    "listscraps": ["scraps"],
    "doormic": ["ask", "lines"],
    "aislesort": ["groups"],
    "shiftq": ["ask"],
    "bothup": ["cries"],
    "couchmic": ["ask", "lines"],
    "shiftbar": ["people", "shifts"],
    "phonepeek": ["lines"],
    "qrbeam": ["command"],
    "approvetap": ["ask"],
    "laptopawake": ["rules"],
    "packmyth": ["ask", "packs"],
    "cartnight": ["items"],
    "shotpick": ["prompt"],
    "unitrank": ["rows"],
    "nightfeed": ["pov"],
    "watchloop": ["prompt", "apps"],
    "firstping": ["banner", "items"],
    "okfirst": ["subject", "lines"],
    "lidshut": ["claim"],
    "repopick": ["repos", "prompt"],
    "strollerwalk": ["steps"],
    "branchcard": ["branch", "diff"],
    "minutedial": ["big", "ask"],
    "matcry": ["name"],
    "musclemap": ["parts"],
    "tummyclock": ["steps"],
    "trickgrid": ["cards"],
    "awakerule": ["rows"],
    "headcheck": ["items"],
    "matrefs": ["refs", "checked"],
    "chesthug": ["tag", "lines"],
    "powdermyth": ["ask"],
    "balotbaby": ["name"],
    "sweatpore": ["steps"],
    "rashmap": ["spots"],
    "coolkit": ["rows"],
    "fridgenote": ["headline", "rows"],
    "hotdraft": ["headline", "draft"],
    "sinkstack": ["bottles"],
    "pastecalm": ["ask", "paste"],
    "tonedial": ["before", "after"],
    "deskpile": ["headline", "folders"],
    "searchtabs": ["sites"],
    "micplan": ["lines"],
    "datetrail": ["stops"],
    "qflip": ["cards"],
    "lolabuzz": ["msgs"],
    "walkmic": ["spots", "ask"],
    "sitsheet": ["sections"],
    "whovoice": ["ask"],
    "napdesk": ["task"],
    "connplug": ["rows"],
    "scriptvoice": ["prompt", "script"],
    "hopcut": ["old", "new"],
    "skipshelf": ["items"],
    "rashtiers": ["tiers"],
    "sampayrefs": ["refs", "checked"],
    "breezecard": ["tag", "lines"],
    "diaperpeek": ["ask"],
    "changemat": ["name"],
    "daystrip": ["steps"],
    "milkpair": ["sides"],
    "swatchfan": ["chips"],
    "alarmswatch": ["swatches"],
    "wipesrefs": ["refs", "checked"],
    "cleancard": ["tag", "lines"],
    "stumphook": ["ask"],
    "cordworry": ["name"],
    "airfold": ["rows"],
    "spongebath": ["tips"],
    "stumpdays": ["marks"],
    "navelalarm": ["rows"],
    "kitrefs": ["refs", "checked"],
    "navelcard": ["tag", "lines"],
    "toothmyth": ["ask"],
    "droolbib": ["name"],
    "toothtime": ["marks"],
    "nocause": ["items"],
    "gumsigns": ["signs"],
    "coolring": ["tips"],
    "toothalarm": ["rows"],
    "toothrefs": ["refs", "checked"],
    "smilecard": ["tag", "lines"],
    "zerodrop": ["ask", "big"],
    "lolacup": ["name"],
    "milkfill": ["pct"],
    "eggtummy": ["egg"],
    "scoopcheck": ["rules"],
    "sunswitch": ["cards"],
    "cupday": ["month", "steps"],
    "wetalarm": ["rows"],
    "jugrefs": ["refs", "checked"],
    "bottlecard": ["tag", "lines"],
    "eyeq": ["ask"],
    "crossnap": ["name"],
    "eyelearn": ["steps"],
    "foldpeek": ["look", "real"],
    "whycheck": ["rows"],
    "eyealarm": ["rows"],
    "eyerefs": ["refs", "checked"],
    "peekcard": ["tag", "lines"],
    "spotq": ["ask"],
    "chestnap": ["name"],
    "skullmap": ["rows"],
    "pulsefeel": ["rows"],
    "spotclose": ["cards"],
    "domealarm": ["rows"],
    "bonnetrefs": ["refs", "checked"],
    "palmcard": ["tag", "lines"],
    "breathq": ["ask"],
    "cribwatch": ["name"],
    "pausewave": ["rows"],
    "noisecheck": ["tiles"],
    "calmcheck": ["rows"],
    "lungalarm": ["rows"],
    "mobilerefs": ["refs", "checked"],
    "breathcard": ["tag", "lines"],
    "flatq": ["ask"],
    "crownpat": ["name"],
    "platemap": ["rows"],
    "pillowx": ["rows"],
    "turnweek": ["tiles"],
    "tiltflag": ["rows"],
    "quiltrefs": ["refs", "checked"],
    "cuddlecard": ["tag", "lines"],
    "sabinila": ["ask"],
    "downup": ["rows"],
    "crymeter": ["rows"],
    "bigverdict": ["ask", "verdict"],
    "cribbreak": ["rows"],
    "crytalk": ["groups"],
    "verdictrefs": ["refs", "checked"],
    "lolahug": ["tag", "lines"],
    "ulanq": ["ask"],
    "rainpane": ["rows"],
    "dropscope": ["rows"],
    "splashstamp": ["ask", "verdict"],
    "sinksuds": ["rows"],
    "umbreltier": ["groups"],
    "puddlerefs": ["refs", "checked"],
    "payongcard": ["tag", "lines"],
    "bumpcount": ["ask", "big"],
    "mirrorpeek": ["name"],
    "twinbumps": ["cards"],
    "bumpclock": ["bars"],
    "dodont": ["dos", "donts"],
    "skinladder": ["groups"],
    "soaprefs": ["refs", "checked"],
    "kisscard": ["tag", "lines"],
    "flakepov": ["ask"],
    "andq": ["ask"],
    "walkwhy": ["rows"],
    "walkcheck": ["rows"],
    "walkhazard": ["tiles"],
    "walkstamp": ["ask", "verdict"],
    "walkswap": ["rows"],
    "walktier": ["groups"],
    "wheelrefs": ["refs", "checked"],
    "walkcard": ["tag", "lines"],
    "towelhair": ["name"],
    "capnamed": ["name", "nots"],
    "softbrush": ["steps"],
    "nopickx": ["donts"],
    "hairgrow": ["stages"],
    "capflags": ["groups"],
    "combrefs": ["refs", "checked"],
    "brushcard": ["tag", "lines"],
    "tintq": ["ask"],
    "lolawindow": ["name"],
    "bilidown": ["name", "zones"],
    "lightlook": ["looks"],
    "sunnope": ["quote"],
    "feedclock": ["count"],
    "tintflags": ["groups"],
    "lamprefs": ["refs", "checked"],
    "glowcard": ["tag", "lines"],
    "dilaq": ["ask", "opts"],
    "dilapov": ["name"],
    "dilavs": ["cards"],
    "dilawipe": ["left", "right"],
    "dilawhy": ["rows"],
    "dilamom": ["rows"],
    "dilatiers": ["groups"],
    "dilarefs": ["refs", "checked"],
    "dilacard": ["tag", "lines"],
    "tbiq": ["ask"],
    "tbiwhy": ["rows"],
    "tbicheck": ["rows"],
    "tbivs": ["strips"],
    "tbistamp": ["ask", "verdict"],
    "tbido": ["rows"],
    "tbitier": ["groups"],
    "tbirefs": ["refs", "checked"],
    "tbicard": ["tag", "lines"],
    "tgtq": ["ask"],
    "tgtwhy": ["rows"],
    "tgtcheck": ["rows"],
    "tgthours": ["strips", "times"],
    "tgtstamp": ["ask", "verdict"],
    "tgtdo": ["rows"],
    "tgttier": ["groups"],
    "tgtrefs": ["refs", "checked"],
    "tgtcard": ["tag", "lines"],
    "algq": ["ask"],
    "algwhy": ["rows"],
    "algcheck": ["rows"],
    "algday": ["strips", "times"],
    "algstamp": ["ask", "verdict"],
    "algdo": ["rows"],
    "algtier": ["groups"],
    "algrefs": ["refs", "checked"],
    "algcard": ["tag", "lines"],
    "lmgq": ["ask"],
    "lmgwhy": ["rows"],
    "lmgcheck": ["rows"],
    "lmgfeel": ["rows"],
    "lmgstamp": ["ask", "verdict"],
    "lmgdo": ["rows"],
    "lmgtier": ["groups"],
    "lmgrefs": ["refs", "checked"],
    "lmgcard": ["tag", "lines"],
    "skgq": ["ask"],
    "skgwhy": ["rows"],
    "skgcheck": ["rows"],
    "skgage": ["stops"],
    "skgstamp": ["ask", "verdict"],
    "skgdo": ["rows"],
    "skgtier": ["rows"],
    "skgrefs": ["refs", "checked"],
    "skgcard": ["tag", "lines"],
    "sakq": ["ask"],
    "sakwhy": ["rows"],
    "sakcheck": ["rows"],
    "sakshield": ["items"],
    "sakstamp": ["ask", "verdict"],
    "sakdo": ["rows"],
    "saktier": ["groups"],
    "sakrefs": ["refs", "checked"],
    "sakcard": ["tag", "lines"],
    "tngq": ["ask"],
    "tngwhy": ["rows"],
    "tngcheck": ["rows"],
    "tngrisk": ["items"],
    "tngstamp": ["ask", "verdict"],
    "tnghold": ["rows"],
    "tngtier": ["groups"],
    "tngrefs": ["refs", "checked"],
    "tngcard": ["tag", "lines"],
    "cerq": ["ask"],
    "cerwhy": ["rows"],
    "cercheck": ["rows"],
    "cerrisk": ["items"],
    "cerstamp": ["ask", "verdict"],
    "cerdo": ["rows"],
    "certier": ["groups"],
    "cerrefs": ["refs", "checked"],
    "cercard": ["tag", "lines"],
    "sapatq": ["ask", "checks"],
    "sapatpov": ["name"],
    "sapatcue": ["cues"],
    "sapatfeed": ["rows"],
    "sapatdiaper": ["days"],
    "sapatweigh": ["rows"],
    "sapattiers": ["groups"],
    "sapatrefs": ["refs", "checked"],
    "sapatcard": ["tag", "lines"],
    "sldq": ["ask"],
    "sldpov": ["name"],
    "sldage": ["stops", "rows"],
    "sldsigns": ["rows"],
    "sldvs": ["left", "right"],
    "sldfirst": ["rows"],
    "sldtier": ["groups"],
    "sldrefs": ["refs", "checked"],
    "sldcard": ["tag", "lines"],
    "heleq": ["big", "ask"],
    "helepov": ["name"],
    "helenorm": ["rows"],
    "helesteps": ["steps"],
    "helesame": ["items"],
    "heledrowsy": ["pill"],
    "helesafe": ["items"],
    "heletier": ["groups"],
    "helerefs": ["refs", "checked"],
    "helecard": ["tag", "lines"],
    "subq": ["big", "ask"],
    "subpov": ["name"],
    "subwhy": ["rows"],
    "subbawal": ["items"],
    "subrules": ["items"],
    "subbatt": ["devices"],
    "subtier": ["groups"],
    "subrefs": ["refs", "checked"],
    "subcard": ["tag", "lines"],
    "blnq": ["big", "ask"],
    "blnpov": ["name"],
    "blnvs": ["slots"],
    "blnwhy": ["rows"],
    "blnseat": ["items"],
    "blncut": ["cut"],
    "blnready": ["rows"],
    "blntier": ["groups"],
    "blnrefs": ["refs", "checked"],
    "blncard": ["tag", "lines"],
    "ngpq": ["big", "ask"],
    "ngppov": ["name"],
    "ngpgum": ["rows"],
    "ngpstart": ["rows"],
    "ngpsmear": ["size"],
    "ngpday": ["slots"],
    "ngpbote": ["items"],
    "ngptier": ["groups"],
    "ngprefs": ["refs", "checked"],
    "ngpcard": ["tag", "lines"],
    "duaq": ["big", "ask"],
    "duapov": ["name"],
    "duawhy": ["rows"],
    "duaflat": ["spots"],
    "duanot": ["items"],
    "duamove": ["rows"],
    "duatier": ["groups"],
    "duarefs": ["refs", "checked"],
    "duacard": ["tag", "lines"],
    "hlgq": ["big", "ask"],
    "hlgpov": ["name"],
    "hlgwhy": ["rows"],
    "hlgnever": ["spots"],
    "hlgdo": ["rows"],
    "hlgafter": ["rows"],
    "hlgtier": ["groups"],
    "hlgrefs": ["refs", "checked"],
    "hlgcard": ["tag", "lines"],
    "kstq": ["big", "ask"],
    "kstpov": ["name"],
    "kstarms": ["no", "yes", "stat"],
    "kstrear": ["rows"],
    "kstfit": ["rows"],
    "kstride": ["rows"],
    "ksttier": ["groups"],
    "kstrefs": ["refs", "checked"],
    "kstcard": ["tag", "lines"],
    "dprq": ["big", "ask"],
    "dprpov": ["name"],
    "dprwhy": ["rows"],
    "dprsteps": ["rows"],
    "dprskip": ["rows"],
    "dprtier": ["groups"],
    "dprrefs": ["refs", "checked"],
    "dprcard": ["tag", "lines"],
    "balq": ["ask"],
    "balpov": ["name"],
    "balname": ["name", "lines"],
    "balvs": ["left", "right"],
    "balyear": ["stops", "rows"],
    "balother": ["name", "rows"],
    "baltier": ["groups"],
    "balrefs": ["refs", "checked"],
    "balcard": ["tag", "lines"],
    "cluq": ["ask"],
    "clupov": ["name"],
    "cluwhat": ["usual", "cluster", "lines"],
    "clumilk": ["rows"],
    "clusign": ["items"],
    "cluhelp": ["rows"],
    "clutier": ["groups"],
    "clurefs": ["refs", "checked"],
    "clucard": ["tag", "lines"],
    "ngitiq": ["ask"],
    "ngitipov": ["name"],
    "ngititwo": ["reflex", "social"],
    "ngitiplay": ["rows"],
    "ngiticheck": ["items"],
    "ngitikorek": ["since", "early", "corrected"],
    "ngititier": ["groups"],
    "ngitirefs": ["refs", "checked"],
    "ngiticard": ["tag", "lines"],
    "iriq": ["ask"],
    "iripov": ["name"],
    "iriwhy": ["rows"],
    "iritest": ["ok", "no"],
    "iriweek": ["rows"],
    "irihelp": ["rows"],
    "iritier": ["groups"],
    "irirefs": ["refs", "checked"],
    "iricard": ["tag", "lines"],
    "puyatq": ["ask"],
    "puyatpov": ["name"],
    "puyatwomb": ["rows"],
    "puyatsun": ["rows"],
    "puyatmoon": ["rows"],
    "puyatnap": ["no", "ok"],
    "puyatweeks": ["marks"],
    "puyattier": ["groups"],
    "puyatrefs": ["refs", "checked"],
    "puyatcard": ["tag", "lines"],
    "layoq": ["ask"],
    "layopov": ["name"],
    "layoage": ["marks"],
    "layowhy": ["rows"],
    "layopeek": ["rows"],
    "layobye": ["steps"],
    "layotier": ["groups"],
    "layorefs": ["refs", "checked"],
    "layocard": ["tag", "lines"],
    "paligoq": ["ask", "tiles"],
    "pawisdad": ["name"],
    "tubweek": ["label"],
    "toptail": ["spots"],
    "elbowdip": ["rows"],
    "handstay": ["rows"],
    "tubtiers": ["groups"],
    "bubblerefs": ["refs", "checked"],
    "towelcard": ["tag", "lines"],
    "tsupq": ["ask"],
    "tsupcry": ["name"],
    "tsupwhen": ["cards"],
    "tsupnap": ["rows"],
    "tsupfeed": ["rows"],
    "honeyx": ["stat"],
    "tsupsafe": ["rows"],
    "tsuptiers": ["groups"],
    "tsuprefs": ["refs", "checked"],
    "tsupcard": ["tag", "lines"],
    "tihayaq": ["ask"],
    "cribnight": ["name"],
    "posecards": ["cards"],
    "pipeslide": ["name"],
    "barecrib": ["rules"],
    "roomnear": ["rows"],
    "rollboth": ["steps"],
    "sleeptiers": ["groups"],
    "moonrefs": ["refs", "checked"],
    "tihayacard": ["tag", "lines"],
    "kukoq": ["ask"],
    "kukonap": ["name"],
    "wavehand": ["name"],
    "trimtools": ["tools"],
    "naptrim": ["opts"],
    "tippress": ["rules"],
    "nailcal": ["rows"],
    "nailtiers": ["groups"],
    "clipperrefs": ["refs", "checked"],
    "kukocard": ["tag", "lines"],
    "tearq": ["ask"],
    "mutamorn": ["name"],
    "ductmap": ["name"],
    "cottonsteps": ["steps"],
    "swabmaybe": ["rules"],
    "ductyear": ["big"],
    "eyetiers": ["groups"],
    "tissuerefs": ["refs", "checked"],
    "eyecard": ["tag", "lines"],
    "halikq": ["ask"],
    "halikwhy": ["rows"],
    "halikcheck": ["rows"],
    "halikheal": ["steps", "label"],
    "halikstamp": ["ask", "verdict"],
    "halikdo": ["rows"],
    "haliktier": ["groups"],
    "halikrefs": ["refs", "checked"],
    "halikcard": ["tag", "lines"],
    "wikaq": ["ask"],
    "wikawhy": ["rows"],
    "wikacheck": ["rows"],
    "wikawords": ["pair", "label"],
    "wikastamp": ["ask", "verdict"],
    "wikatalk": ["rows"],
    "wikatier": ["groups"],
    "wikarefs": ["refs", "checked"],
    "wikacard": ["tag", "lines"],
    "bigkisq": ["ask"],
    "pusodwhy": ["rows"],
    "holecheck": ["rows"],
    "closeyears": ["pct", "label"],
    "bandstamp": ["ask", "verdict"],
    "letbe": ["rows"],
    "bulgetier": ["groups"],
    "sashrefs": ["refs", "checked"],
    "pusodcard": ["tag", "lines"],
    "twominds": ["pov", "left", "right"],
    "twosetup": ["cols"],
    "nightsend": ["prompt"],
    "assignlist": ["rows"],
    "nightcheck": ["checks"],
    "mcardq": ["ask", "card"],
    "linkonce": ["site", "steps"],
    "brewsend": ["prompt"],
    "optpick": ["options", "pick"],
    "exportduo": ["outs"],
    "printpage": ["title", "rows"],
    "capswitch": ["path", "toggle"],
    "bookprompt": ["prompt"],
    "qaloop": ["pairs"],
    "pdfdrop": ["file", "sections"],
    "rcptfan": ["claim", "receipts", "file"],
    "snapstack": ["photos"],
    "sheetask": ["prompt"],
    "cellgrid": ["file", "rows", "totals"],
    "weekloop": ["checks", "ask", "file2"],
    "billq": ["question", "bills", "count"],
    "billprompt": ["explain", "prompt"],
    "boardbuild": ["title", "rows"],
    "pinhome": ["steps"],
    "wgtcatch": ["line", "facts"],
    "askloop": ["pov", "asks", "page"],
    "nlinkset": ["site", "steps", "from", "to"],
    "famprompt": ["toggle", "prompt"],
    "pagebuild": ["title", "rows", "chores"],
    "shareedit": ["email", "perm", "items"],
    "learnq": ["q", "books"],
    "waveicon": ["mic", "wave"],
    "tutorsay": ["say", "ideas"],
    "hushmode": ["from", "to", "button"],
    "recapflip": ["bubbles", "prompt", "bullets"],
    "grabhand": ["call", "tiles"],
    "dayclock": ["stops"],
    "lidrule": ["left", "right"],
    "planbadge": ["rows"],
    "reviewgate": ["head", "gates"],
    "retypestack": ["head", "msg", "nights"],
    "remembernote": ["prompt", "topic", "rules"],
    "nightask": ["prompt", "title", "meals"],
    "memtopics": ["path", "topics", "lines"],
    "memoff": ["head", "nots", "switch"],
    "tlclaim": ["head", "big", "unit", "words"],
    "langpick": ["path", "langs", "pick"],
    "kyramic": ["lines"],
    "hatilist": ["title", "left", "right", "rows"],
    "micwave": ["mic", "wave"],
    "tabdoc": ["head", "title", "tabs"],
    "gcflood": ["title", "msgs", "spam"],
    "docprompt": ["shots", "prompt"],
    "tabfill": ["title", "tabs"],
    "linkshare": ["app", "web"],
    "qwcold": ["head", "win", "lines", "key"],
    "qwswitch": ["path", "rows"],
    "qwkeyhold": ["field", "said", "out", "keys"],
    "qwspeak": ["doc", "keys", "ask", "card"],
    "qwrules": ["head", "rules"],
    "cpjam": ["head", "client", "screen"],
    "cpdash": ["needs", "tile"],
    "cpask": ["said", "reply"],
    "cpdoc": ["ask", "title", "plan"],
    "cppark": ["rule", "doc", "check"],
    "scamq": ["head", "sender", "text", "link", "ask"],
    "shotguard": ["rule", "text", "link", "cover"],
    "redask": ["menu", "pick", "prompt"],
    "flagpins": ["text", "link", "flags", "verify", "warn"],
    "antiscam": ["paths", "dial"],
    "ctrfirst": ["head", "doc", "rows"],
    "pdfpick": ["menu", "pick", "file"],
    "clauseask": ["prompt", "tags"],
    "pagecite": ["rows", "clause"],
    "askclient": ["head", "qs", "warns"],
    "plkq": ["head", "rows", "left"],
    "plkwave": ["labels"],
    "plkplan": ["prompt", "items"],
    "plkstall": ["picks", "reply"],
    "plkleft": ["ask", "missing"],
    "kpq": ["head", "subject", "outs"],
    "kpconn": ["def", "prompt"],
    "kpplug": ["name", "skills", "def"],
    "kpslash": ["def", "prompt", "options"],
    "kpdocx": ["prompt", "sections", "checks"],
    "pjq": ["head", "files", "q"],
    "pjshelf": ["items", "def", "steps"],
    "pjrules": ["lines"],
    "pjnight": ["msg", "reply"],
    "pjcarry": ["rule", "wrong"],
    "tiraq": ["head", "foods", "days"],
    "tirasnap": ["foods", "steps", "paths"],
    "tiraask": ["lines"],
    "tiramenu": ["days", "link"],
    "tirarules": ["head", "rules"],
    "phxq": ["head", "cards"],
    "phxapps": ["apps"],
    "phxalarm": ["lines", "time"],
    "phxcards": ["event", "msg"],
    "phxtips": ["head", "tips"],
    "bshq": ["head", "rows"],
    "bshask": ["lines", "card"],
    "bshgrid": ["cols", "rows"],
    "bshnight": ["ask", "row"],
    "bshtips": ["head", "tips"],
    "wbdq": ["head", "groups"],
    "wbdask": ["lines", "card"],
    "wbdsort": ["groups", "notes"],
    "wbdtime": ["ask", "days"],
    "wbdtips": ["head", "tips"],
    "gcdq": ["head", "blocks"],
    "lskq": ["head", "title", "tabs", "lines"],
    "lskset": ["path", "mic", "wave"],
    "lsktalk": ["lines", "turns"],
    "lskdoc": ["ask", "title", "tabs"],
    "lsktips": ["head", "tips"],
    "inbq": ["head", "rows"],
    "inblink": ["steps", "app"],
    "inbask": ["lines", "rows"],
    "inbsend": ["ask", "draft", "send"],
    "inbtips": ["head", "tips"],
    "acdq": ["head", "rows"],
    "acdadd": ["query", "name"],
    "acdask": ["lines", "lessons"],
    "acdstep": ["turns"],
    "acdtips": ["head", "tips"],
    "ulmq": ["head", "rows", "result"],
    "ulmset": ["name"],
    "ulmask": ["lines", "rows"],
    "ulmtool": ["items", "ok"],
    "ulmtips": ["head", "tips"],
    "gcdlink": ["steps", "app"],
    "gcdask": ["lines", "plan"],
    "gcdadd": ["ask", "events"],
    "gcdtips": ["head", "tips"],
    "soloclick": ["line", "clicks"], "talkwave": ["name", "keys", "words"], "sheetsnap": ["title", "rows"],
    "calslide": ["days", "call", "block"], "circlehint": ["app", "menu", "target"], "holdup": ["card", "toast"],
    "usagejar": ["jar", "chips"],
    "startlepov": ["ask"],
    "nightsearch": ["query"],
    "moroname": ["name", "steps"],
    "triggertiles": ["tiles"],
    "fadecurve": ["pins"],
    "swaddlecheck": ["rows"],
    "stoplight": ["tiers"],
    "stamprefs": ["refs", "checked"],
    "nightlight": ["tag", "lines"],
    "vibelist": ["title", "rows"],
    "shnscroll": ["tiles"],
    "cablelink": ["steps"],
    "vibeprompt": ["prompt"],
    "finetags": ["tags"],
}
LIMITS = {  # max characters, so text stays on its line(s); (low, high) = allowed entry counts
    "triblame.ask": 30, "triblame.name": 8, "triblame.say": 22, "triblame.stamp": 14,
    "tapgrid.title": 22, "tapgrid.btns": (2, 4), "tapgrid.icon": 2, "tapgrid.label": 10, "tapgrid.log": 22, "tapgrid.stamp": 10,
    "triphone.hub": 10, "triphone.name": 8, "triphone.events": (1, 4), "triphone.icon": 2, "triphone.text": 12, "triphone.time": 8,
    "triphone.stamp": 22,
    "mcardq.ask": (1, 2), "mcardq.line": 24, "mcardq.card": 16, "mcardq.clock": 12, "mcardq.stamp": 14,
    "linkonce.site": 16, "linkonce.steps": (3, 6), "linkonce.step": 14, "linkonce.signin": 22, "linkonce.done": 18,
    "linkonce.chips": (0, 2), "linkonce.chip": 28,
    "brewsend.time": 10, "brewsend.toggle": 20, "brewsend.prompt": (1, 6), "brewsend.line": 30, "brewsend.work": 26,
    "optpick.title": 24, "optpick.name": 10, "optpick.sub": 14, "optpick.options": (2, 3), "optpick.label": 14,
    "optpick.badge": 26, "optpick.edit": 26,
    "exportduo.title": 24, "exportduo.outs": (2, 2), "exportduo.fmt": 5, "exportduo.use": 18, "exportduo.notes": (0, 3),
    "exportduo.note": 30,
    "printpage.title": 18, "printpage.rows": (2, 4), "printpage.row": 22, "printpage.book": 14, "printpage.stamp": 12,
    "capswitch.path": (2, 4), "capswitch.step": 14, "capswitch.toggle": 34, "capswitch.chips": (0, 2), "capswitch.chip": 32,
    "bookprompt.time": 10, "bookprompt.prompt": (2, 7), "bookprompt.line": 30, "bookprompt.mark": 30,
    "qaloop.pairs": (2, 3), "qaloop.q": 28, "qaloop.a": 28, "qaloop.total": 9, "qaloop.done": 24,
    "pdfdrop.file": 26, "pdfdrop.title": 18, "pdfdrop.sections": (2, 4), "pdfdrop.section": 16, "pdfdrop.photo": 14,
    "pdfdrop.outs": (0, 2), "pdfdrop.out": 14, "pdfdrop.notes": (0, 2), "pdfdrop.note": 30,
    "rcptfan.claim": 22, "rcptfan.receipts": (2, 6), "rcptfan.receipt": 12, "rcptfan.file": 22, "rcptfan.stamp": 12,
    "snapstack.photos": (2, 6), "snapstack.photo": 10, "snapstack.pick": 8, "snapstack.chips": (0, 2), "snapstack.chip": 32,
    "sheetask.prompt": (2, 7), "sheetask.line": 32, "sheetask.mark": 32, "sheetask.why": 32, "sheetask.label": 12,
    "sheetask.demo": (2, 3), "sheetask.amount": 99999,
    "cellgrid.file": 24, "cellgrid.rows": (2, 5), "cellgrid.date": 6, "cellgrid.item": 13, "cellgrid.cat": 9,
    "cellgrid.amount": 99999, "cellgrid.totals": (1, 2), "cellgrid.label": 12, "cellgrid.formula": 30, "cellgrid.note": 22,
    "weekloop.checks": (1, 3), "weekloop.check": 18, "weekloop.tag": 12, "weekloop.attach": (1, 3), "weekloop.chip": 14,
    "weekloop.ask": 28, "weekloop.file2": 24, "weekloop.notes": (0, 2), "weekloop.note": 30,
    "billq.question": 30, "billq.bills": (3, 9), "billq.bill": 12, "billq.count": 99, "billq.unit": 10, "billq.stamp": 14,
    "billprompt.explain": 46, "billprompt.prompt": (2, 7), "billprompt.line": 34, "billprompt.chips": (0, 2), "billprompt.chip": 28,
    "boardbuild.title": 26, "boardbuild.rows": (3, 6), "boardbuild.name": 12, "boardbuild.days": 12, "boardbuild.paidNote": 14,
    "boardbuild.ask": 30,
    "pinhome.steps": (3, 7), "pinhome.step": 18, "pinhome.widget": 12, "pinhome.android": 40,
    "wgtcatch.line": 26, "wgtcatch.alt": 30, "wgtcatch.facts": (2, 4), "wgtcatch.fact": 34,
    "askloop.pov": 30, "askloop.asks": (2, 5), "askloop.ask": 28, "askloop.page": 22, "askloop.stamp": 12,
    "nlinkset.site": 20, "nlinkset.steps": (3, 6), "nlinkset.step": 12, "nlinkset.from": 10, "nlinkset.to": 10,
    "nlinkset.allow": 22, "nlinkset.chips": (0, 2), "nlinkset.chip": 28,
    "famprompt.time": 10, "famprompt.toggle": 12, "famprompt.prompt": (2, 7), "famprompt.line": 34, "famprompt.work": 26,
    "famprompt.tip": 34,
    "pagebuild.icon": 4, "pagebuild.title": 22, "pagebuild.sample": 10, "pagebuild.head": 12, "pagebuild.rows": (2, 3),
    "pagebuild.time": 8, "pagebuild.task": 14, "pagebuild.who": 6, "pagebuild.chores": (2, 3), "pagebuild.chore": 16,
    "pagebuild.badge": 22, "pagebuild.note": 22,
    "shareedit.email": 24, "shareedit.items": (1, 3), "shareedit.item": 16, "shareedit.perm": 12, "shareedit.chip": 30, "shareedit.tick": 16, "shareedit.ask": 30,
    "shareedit.added": 18,
    "learnq.q": 30, "learnq.books": (2, 4), "learnq.book": 16, "learnq.stamp": 14,
    "waveicon.mic": 26, "waveicon.wave": 26, "waveicon.chips": (0, 3), "waveicon.chip": 26, "waveicon.pick": 22,
    "tutorsay.say": (2, 6), "tutorsay.line": 32, "tutorsay.ideas": (2, 3), "tutorsay.idea": 24, "tutorsay.quiz": 26,
    "tutorsay.sample": 10,
    "hushmode.from": 14, "hushmode.to": 14, "hushmode.button": 16, "hushmode.gear": (0, 2), "hushmode.gearItem": 12,
    "recapflip.bubbles": (2, 4), "recapflip.bubble": 22, "recapflip.prompt": (2, 5), "recapflip.line": 32,
    "recapflip.title": 22, "recapflip.bullets": (3, 5), "recapflip.bullet": 26, "recapflip.chip": 30,
    "grabhand.call": 22, "grabhand.tiles": (2, 4), "grabhand.tile": 8, "grabhand.bubble": 24, "grabhand.stamp": 18,
    "dayclock.stops": (2, 4), "dayclock.time": 6, "dayclock.icon": 4, "dayclock.tool": 18, "dayclock.line": 26,
    "dayclock.task": (2, 4), "dayclock.taskLine": 26, "dayclock.taskTag": 18,
    "lidrule.title": 16, "lidrule.sub": 24, "lidrule.tools": (1, 2), "lidrule.tool": 16, "lidrule.rule": 30,
    "planbadge.title": 22, "planbadge.rows": (2, 4), "planbadge.tool": 16, "planbadge.plans": 26, "planbadge.cross": 14, "planbadge.note": 32,
    "reviewgate.head": 26, "reviewgate.gates": (2, 3), "reviewgate.from": 16, "reviewgate.act": 14, "reviewgate.chip": 30,
    "retypestack.head": 28, "retypestack.msg": 30, "retypestack.nights": (2, 4), "retypestack.night": 10, "retypestack.stamp": 20,
    "remembernote.prompt": (2, 4), "remembernote.line": 34, "remembernote.topic": 24, "remembernote.rules": (3, 5),
    "remembernote.icon": 4, "remembernote.rule": 24, "remembernote.chips": (1, 2), "remembernote.chip": 26,
    "nightask.prompt": (1, 3), "nightask.line": 30, "nightask.tag": 14, "nightask.title": 24, "nightask.meals": (2, 4),
    "nightask.meal": 10, "nightask.dish": 22, "nightask.checks": (1, 3), "nightask.check": 22, "nightask.note": 34,
    "memtopics.path": (2, 4), "memtopics.step": 22, "memtopics.topics": (2, 4), "memtopics.topic": 18,
    "memtopics.lines": (2, 4), "memtopics.line": 24, "memtopics.say": 30,
    "memoff.head": 28, "memoff.nots": (2, 3), "memoff.icon": 4, "memoff.text": 24, "memoff.tag": 10,
    "memoff.switch": 12, "memoff.more": 10, "memoff.tip": 30,
    "tlclaim.head": 28, "tlclaim.big": 4, "tlclaim.from": 4, "tlclaim.unit": 24, "tlclaim.words": (2, 6), "tlclaim.word": 14,
    "tlclaim.stamp": 16,
    "langpick.path": (2, 4), "langpick.step": 22, "langpick.under": 24, "langpick.langs": (3, 5), "langpick.lang": 16,
    "langpick.tag": 8, "langpick.chip": 28,
    "kyramic.tag": 24, "kyramic.lines": (2, 6), "kyramic.line": 34, "kyramic.check": 26, "kyramic.baby": 12,
    "hatilist.title": 24, "hatilist.side": 10, "hatilist.rows": (3, 6), "hatilist.time": 8, "hatilist.text": 18,
    "hatilist.share": 30,
    "micwave.title": 14, "micwave.text": 32, "micwave.chip": 16, "micwave.note": 32,
    "tabdoc.head": 28, "tabdoc.title": 24, "tabdoc.tabs": (2, 4), "tabdoc.name": 11, "tabdoc.text": 30, "tabdoc.stamp": 18,
    "gcflood.title": 22, "gcflood.msgs": (2, 4), "gcflood.from": 10, "gcflood.text": 26, "gcflood.spam": (1, 4), "gcflood.spamtext": 20,
    "gcflood.shots": (1, 20), "gcflood.chip": 30,
    "docprompt.shots": (1, 20), "docprompt.prompt": (2, 5), "docprompt.line": 34, "docprompt.asks": (1, 3), "docprompt.ask": 30,
    "tabfill.title": 26, "tabfill.tabs": (2, 4), "tabfill.name": 11, "tabfill.lines": (1, 2), "tabfill.line": 24, "tabfill.comment": 44,
    "tabfill.check": 28, "tabfill.where": 28,
    "linkshare.title": 16, "linkshare.rows": (2, 3), "linkshare.row": 18, "linkshare.opts": (2, 3), "linkshare.opt": 22,
    "linkshare.link": 28, "linkshare.notes": (1, 3), "linkshare.note": 30,
    "qwcold.head": 26, "qwcold.win": 24, "qwcold.to": 22, "qwcold.lines": (1, 3), "qwcold.line": 30, "qwcold.key": 14,
    "qwcold.baby": 12, "qwcold.stamp": 18,
    "qwswitch.path": (2, 4), "qwswitch.step": 16, "qwswitch.title": 20, "qwswitch.rows": (1, 3), "qwswitch.text": 22,
    "qwswitch.sub": 30, "qwswitch.chips": (1, 3), "qwswitch.chip": 32,
    "qwkeyhold.field": 22, "qwkeyhold.said": 44, "qwkeyhold.strike": 24, "qwkeyhold.out": 30, "qwkeyhold.keys": (1, 2),
    "qwkeyhold.key": 12, "qwkeyhold.os": 16, "qwkeyhold.chip": 30,
    "qwspeak.doc": (2, 3), "qwspeak.line": 30, "qwspeak.keys": (1, 3), "qwspeak.key": 12, "qwspeak.alt": 40,
    "qwspeak.ask": 36, "qwspeak.card": (1, 3), "qwspeak.note": 32,
    "qwrules.head": 26, "qwrules.rules": (2, 4), "qwrules.icon": 4, "qwrules.text": 30, "qwrules.esc": 26,
    "cpjam.head": 24, "cpjam.clock": 9, "cpjam.client": 24, "cpjam.typed": 12, "cpjam.screen": 12, "cpjam.stamp": 16,
    "cpdash.needs": (2, 4), "cpdash.need": 24, "cpdash.no": 26, "cpdash.tile": 10, "cpdash.gear": 2, "cpdash.note": 28,
    "cpask.said": (1, 3), "cpask.line": 34, "cpask.client": 28, "cpask.reply": 28, "cpask.title": 24, "cpask.rows": (1, 3), "cpask.row": 22,
    "cpdoc.ask": 28, "cpdoc.title": 22, "cpdoc.plan": (2, 4), "cpdoc.line": 28, "cpdoc.reply": (1, 2), "cpdoc.wave": 16, "cpdoc.chip": 30,
    "cpdoc.list.title": 16, "cpdoc.list.from": 14, "cpdoc.list.items": (2, 5), "cpdoc.list.item": 12,
    "scamq.head": 22, "scamq.time": 9, "scamq.sender": 16, "scamq.text": 60, "scamq.link": 24, "scamq.ask": 22, "scamq.stamp": 16,
    "shotguard.rule": 26, "shotguard.text": 60, "shotguard.link": 24, "shotguard.cover": (2, 3), "shotguard.item": 14, "shotguard.note": 30,
    "redask.menu": (2, 4), "redask.item": 10, "redask.pick": 10, "redask.prompt": (2, 6), "redask.line": 34, "redask.chip": 26,
    "flagpins.tag": 16, "flagpins.sender": 16, "flagpins.text": 60, "flagpins.link": 24, "flagpins.flags": (2, 4), "flagpins.flag": 20,
    "flagpins.verify": (1, 3), "flagpins.vline": 30, "flagpins.warn": 30,
    "antiscam.paths": (2, 2), "antiscam.q": 30, "antiscam.a": 26, "antiscam.sub": 30, "antiscam.dial": 4, "antiscam.note": 32,
    "ctrfirst.head": 24, "ctrfirst.doc": 18, "ctrfirst.pages": 12, "ctrfirst.rows": (3, 4), "ctrfirst.row": 20, "ctrfirst.page": 6, "ctrfirst.stamp": 18,
    "pdfpick.menu": (2, 4), "pdfpick.item": 10, "pdfpick.pick": 10, "pdfpick.file": 18, "pdfpick.size": 12, "pdfpick.chip": 26, "pdfpick.note": (1, 2), "pdfpick.nline": 18,
    "clauseask.file": 18, "clauseask.prompt": (3, 6), "clauseask.line": 34, "clauseask.tags": (3, 5), "clauseask.tag": 12, "clauseask.icon": 4,
    "pagecite.tag": 16, "pagecite.rows": (2, 3), "pagecite.row": 20, "pagecite.page": 6, "pagecite.of": 14, "pagecite.clause": 60, "pagecite.tip": 30,
    "plkq.head": 26, "plkq.title": 18, "plkq.rows": (3, 5), "plkq.row": 16, "plkq.left": 24, "plkq.stamp": 18,
    "plkwave.labels": (2, 2), "plkwave.label": 26, "plkwave.chip": 26, "plkwave.note": 48,
    "plkplan.tag": 14, "plkplan.prompt": (3, 5), "plkplan.line": 30, "plkplan.title": 18, "plkplan.items": (4, 8), "plkplan.item": 14, "plkplan.icon": 4, "plkplan.sample": 16,
    "plkstall.head": 24, "plkstall.picks": (2, 3), "plkstall.say": 20, "plkstall.text": 12, "plkstall.icon": 4, "plkstall.reply": 30, "plkstall.tip": 28,
    "kpq.head": 26, "kpq.from": 14, "kpq.subject": 28, "kpq.ask": 34, "kpq.outs": (3, 3), "kpq.out": 14, "kpq.icon": 4, "kpq.stamp": 18,
    "kpconn.def": 34, "kpconn.app": 12, "kpconn.prompt": (1, 3), "kpconn.line": 34,
    "kpplug.name": 16, "kpplug.by": 28, "kpplug.desc": 30, "kpplug.skills": (2, 4), "kpplug.skill": 16, "kpplug.def": 40,
    "kpslash.def": 34, "kpslash.menu": (2, 3), "kpslash.item": 16, "kpslash.prompt": (1, 3), "kpslash.line": 34, "kpslash.title": 24,
    "kpslash.options": (2, 2), "kpslash.oname": 22, "kpslash.pro": 24, "kpslash.con": 24, "kpslash.sample": 16,
    "kpdocx.prompt": (1, 2), "kpdocx.line": 34, "kpdocx.file": 22, "kpdocx.sections": (3, 4), "kpdocx.section": 18,
    "kpdocx.checks": (2, 3), "kpdocx.check": 26, "kpdocx.note": 60,
    "pjq.head": 26, "pjq.title": 18, "pjq.files": (2, 3), "pjq.file": 18, "pjq.q": 44, "pjq.ok": 22, "pjq.stamp": 18,
    "pjshelf.title": 18, "pjshelf.items": (3, 3), "pjshelf.item": 14, "pjshelf.icon": 4, "pjshelf.def": 40, "pjshelf.chip": 26,
    "pjshelf.steps": (2, 4), "pjshelf.step": 16,
    "pjrules.title": 26, "pjrules.lines": (2, 5), "pjrules.line": 34, "pjrules.save": 18, "pjrules.toast": 36,
    "pjnight.title": 18, "pjnight.time": 10, "pjnight.msg": 24, "pjnight.reply": (1, 3), "pjnight.rline": 24, "pjnight.sample": 16,
    "pjnight.note": 44, "pjnight.chip": 26,
    "pjcarry.rule": 34, "pjcarry.labels": (2, 2), "pjcarry.label": 12, "pjcarry.title": 20, "pjcarry.wrong": (2, 3), "pjcarry.item": 20,
    "pjcarry.tray": 24, "pjcarry.tip": 44,
    "tiraq.head": 30, "tiraq.foods": (3, 5), "tiraq.food": 4, "tiraq.title": 20, "tiraq.days": (2, 3), "tiraq.day": 26,
    "tiraq.chip": 26, "tiraq.stamp": 18,
    "tirasnap.foods": (3, 6), "tirasnap.food": 4, "tirasnap.steps": (2, 4), "tirasnap.step": 14, "tirasnap.toggle": 16,
    "tirasnap.paths": (1, 2), "tirasnap.path": 32, "tirasnap.note": 44,
    "tiraask.photo": 18, "tiraask.lines": (2, 5), "tiraask.line": 36, "tiraask.search": 30,
    "tiramenu.days": (2, 3), "tiramenu.dtag": 8, "tiramenu.dish": 20, "tiramenu.sample": 12, "tiramenu.link": 30, "tiramenu.ltitle": 30,
    "tiramenu.note": 52,
    "tirarules.head": 24, "tirarules.rules": (3, 3), "tirarules.big": 9, "tirarules.sub": 28, "tirarules.tip": 30, "tirarules.src": 30,
    "phxq.head": 30, "phxq.time": 10, "phxq.cards": (2, 3), "phxq.icon": 4, "phxq.title": 18, "phxq.sub": 20, "phxq.ask": 44, "phxq.stamp": 18,
    "phxapps.title": 16, "phxapps.apps": (4, 4), "phxapps.icon": 4, "phxapps.name": 12, "phxapps.tag": 12, "phxapps.chip": 24,
    "phxapps.perm": 30,
    "phxalarm.lines": (1, 3), "phxalarm.line": 36, "phxalarm.time": 8, "phxalarm.label": 18, "phxalarm.paths": (1, 2), "phxalarm.path": 34,
    "phxcards.ask": 52, "phxcards.date": 12, "phxcards.etime": 10, "phxcards.etitle": 16, "phxcards.app": 12, "phxcards.to": 16,
    "phxcards.lines": (1, 3), "phxcards.mline": 30, "phxcards.note": 40,
    "bshq.head": 30, "bshq.title": 22, "bshq.tag": 16, "bshq.rows": (3, 4), "bshq.name": 10, "bshq.left": 8, "bshq.stamp": 18,
    "bshask.lines": (1, 5), "bshask.line": 44, "bshask.card": 26, "bshask.chips": (1, 3), "bshask.chip": 22,
    "bshgrid.title": 22, "bshgrid.tag": 16, "bshgrid.cols": (3, 3), "bshgrid.col": 7, "bshgrid.rows": (3, 4), "bshgrid.name": 9,
    "bshgrid.cell": 7, "bshgrid.formula": 14, "bshgrid.rule": 26,
    "bshnight.time": 10, "bshnight.ask": 34, "bshnight.name": 9, "bshnight.cell": 7, "bshnight.card": 26, "bshnight.note": 34,
    "wbdq.head": 30, "wbdq.title": 24, "wbdq.tag": 16, "wbdq.groups": (3, 3), "wbdq.name": 12, "wbdq.items": (1, 2), "wbdq.item": 16, "wbdq.stamp": 18,
    "wbdask.lines": (1, 5), "wbdask.line": 46, "wbdask.card": 26, "wbdask.chips": (1, 4), "wbdask.chip": 30,
    "wbdsort.title": 24, "wbdsort.groups": (3, 3), "wbdsort.group": 12, "wbdsort.notes": (4, 7), "wbdsort.note": 16, "wbdsort.links": (0, 3), "wbdsort.rule": 30,
    "wbdtime.ask": 38, "wbdtime.days": (3, 3), "wbdtime.day": 8, "wbdtime.items": (1, 2), "wbdtime.item": 16, "wbdtime.gapAsk": 44, "wbdtime.gap": 18, "wbdtime.note": 34,
    "lskq.head": 34, "lskq.title": 34, "lskq.tag": 14, "lskq.who": 10, "lskq.tabs": (2, 3), "lskq.tab": 12, "lskq.lines": (1, 3), "lskq.line": 38, "lskq.stamp": 18,
    "lskset.path": 32, "lskset.from": 10, "lskset.lang": 10, "lskset.badge": 8, "lskset.big": 18, "lskset.sub": 28,
    "lsktalk.lines": (1, 4), "lsktalk.line": 38, "lsktalk.turns": (2, 4), "lsktalk.turn": 34, "lsktalk.saved": 26, "lsktalk.tag": 12,
    "lskdoc.ask": 38, "lskdoc.ask2": 38, "lskdoc.question": 32, "lskdoc.title": 34, "lskdoc.tabs": (2, 4), "lskdoc.tab": 12, "lskdoc.lines": (0, 2), "lskdoc.line": 38, "lskdoc.chip": 26,
    "lsktips.head": 24, "lsktips.tips": (3, 3), "lsktips.icon": 4, "lsktips.big": 12, "lsktips.sub": 28, "lsktips.warn": 44,
    "inbq.head": 30, "inbq.box": 18, "inbq.tag": 10, "inbq.rows": (2, 3), "inbq.who": 18, "inbq.what": 20, "inbq.mark": 12, "inbq.stamp": 18,
    "inblink.url": 26, "inblink.steps": (3, 3), "inblink.step": 20, "inblink.app": 14, "inblink.perm": 18,
    "inbask.lines": (1, 4), "inbask.line": 42, "inbask.tag": 10, "inbask.rows": (2, 3), "inbask.who": 8, "inbask.what": 20, "inbask.level": 10, "inbask.link": 24,
    "inbsend.ask": 32, "inbsend.ask2": 32, "inbsend.to": 18, "inbsend.draft": (1, 3), "inbsend.line": 28, "inbsend.send": 32, "inbsend.tool": 18, "inbsend.sent": 18,
    "inbtips.head": 24, "inbtips.tips": (3, 3), "inbtips.icon": 4, "inbtips.big": 12, "inbtips.sub": 30, "inbtips.warn": 44,
    "acdq.head": 30, "acdq.box": 26, "acdq.tag": 10, "acdq.rows": (2, 3), "acdq.row": 24, "acdq.chip": 14, "acdq.stamp": 18,
    "acdadd.url": 26, "acdadd.query": 20, "acdadd.name": 18, "acdadd.by": 22, "acdadd.btn": 8, "acdadd.done": 12, "acdadd.chips": (0, 3), "acdadd.chip": 16,
    "acdask.lines": (1, 6), "acdask.line": 30, "acdask.title": 24, "acdask.tag": 10, "acdask.lessons": (2, 3), "acdask.lesson": 24, "acdask.link": 26,
    "acdstep.prog": (1, 2), "acdstep.progItem": 14, "acdstep.turns": (3, 5), "acdstep.text": 34, "acdstep.tag": 10, "acdstep.link": 26, "acdstep.linkSub": 30,
    "acdtips.head": 24, "acdtips.tips": (3, 3), "acdtips.icon": 4, "acdtips.big": 12, "acdtips.sub": 28, "acdtips.warn": 44,
    "ulmq.head": 30, "ulmq.box": 22, "ulmq.tag": 10, "ulmq.rows": (2, 3), "ulmq.row": 20, "ulmq.result": 24, "ulmq.chip": 16, "ulmq.stamp": 18,
    "ulmset.url": 28, "ulmset.sect": 20, "ulmset.name": 22, "ulmset.sub": 30, "ulmset.chips": (0, 3), "ulmset.chip": 18,
    "ulmask.lines": (1, 6), "ulmask.line": 30, "ulmask.title": 20, "ulmask.tag": 10, "ulmask.rows": (2, 4), "ulmask.row": 12, "ulmask.note": 30,
    "ulmtool.title": 20, "ulmtool.tag": 10, "ulmtool.items": (3, 6), "ulmtool.item": 10, "ulmtool.okHead": 16, "ulmtool.ok": (1, 3), "ulmtool.okItem": 22, "ulmtool.buyHead": 16, "ulmtool.buy": (0, 2), "ulmtool.buyItem": 22,
    "ulmtips.head": 24, "ulmtips.tips": (3, 3), "ulmtips.icon": 4, "ulmtips.big": 12, "ulmtips.sub": 24, "ulmtips.warn": 44,
    "gcdq.head": 30, "gcdq.day": 16, "gcdq.tag": 16, "gcdq.people": (2, 2), "gcdq.person": 8, "gcdq.meets": (0, 3), "gcdq.meet": 14, "gcdq.blocks": (2, 6), "gcdq.stamp": 18,
    "gcdlink.url": 26, "gcdlink.steps": (3, 3), "gcdlink.step": 30, "gcdlink.app": 20, "gcdlink.chips": (0, 3), "gcdlink.chip": 26,
    "gcdask.lines": (1, 5), "gcdask.line": 44, "gcdask.planHead": 24, "gcdask.plan": (2, 5), "gcdask.time": 12, "gcdask.note": 22, "gcdask.people": (2, 2), "gcdask.person": 8,
    "gcdadd.ask": 44, "gcdadd.ask2": 44, "gcdadd.tool": 22, "gcdadd.day": 16, "gcdadd.events": (2, 6), "gcdadd.guest": 12, "gcdadd.people": (2, 2), "gcdadd.person": 8, "gcdadd.note": 40,
    "gcdtips.head": 24, "gcdtips.tips": (3, 3), "gcdtips.icon": 4, "gcdtips.big": 14, "gcdtips.sub": 34, "gcdtips.warn": 44,
    "wbdtips.head": 24, "wbdtips.tips": (3, 3), "wbdtips.icon": 4, "wbdtips.big": 12, "wbdtips.sub": 34, "wbdtips.warn": 44,
    "bshtips.head": 24, "bshtips.tips": (3, 3), "bshtips.icon": 4, "bshtips.big": 12, "bshtips.sub": 34, "bshtips.warn": 44,
    "phxtips.head": 24, "phxtips.tips": (3, 3), "phxtips.icon": 4, "phxtips.big": 12, "phxtips.sub": 30, "phxtips.paths": (1, 2), "phxtips.path": 34,
    "plkleft.head": 24, "plkleft.ask": 28, "plkleft.title": 18, "plkleft.missing": (1, 3), "plkleft.item": 14, "plkleft.warns": (1, 2), "plkleft.warn": 30,
    "askclient.head": 24, "askclient.to": 16, "askclient.qs": (2, 3), "askclient.q": 30, "askclient.send": 12, "askclient.warns": (1, 2), "askclient.warn": 30,
    "cppark.rule": 22, "cppark.law": 28, "cppark.chat": 14, "cppark.doc": 22, "cppark.check": 12, "cppark.send": 12, "cppark.home": 22,
    "soloclick.line": 30, "soloclick.clicks": (2, 6), "soloclick.sheet": 18,
    "talkwave.name": 18, "talkwave.keys": (1, 3), "talkwave.key": 10, "talkwave.words": (2, 4), "talkwave.word": 24, "talkwave.action": 10,
    "sheetsnap.title": 22, "sheetsnap.rows": (3, 5), "sheetsnap.name": 12, "sheetsnap.due": 8,
    "calslide.day": 10, "calslide.text": 14, "calslide.time": 8,
    "circlehint.app": 18, "circlehint.menu": (3, 5), "circlehint.item": 12, "circlehint.sticker": 18,
    "holdup.card": 18, "holdup.toast": 20, "holdup.keys": (1, 3), "holdup.key": 6, "holdup.count": 9,
    "usagejar.jar": 16, "usagejar.mic": 16, "usagejar.chips": (2, 4), "usagejar.chip": 26,
    "guide.stops": (1, 4),
    "twominds.pov": 26, "twominds.who": 10, "twominds.items": (2, 4), "twominds.item": 14, "twominds.stamp": 12,
    "twosetup.cols": (2, 2), "twosetup.head": 18, "twosetup.steps": (1, 3), "twosetup.step": 22, "twosetup.chips": (0, 2),
    "twosetup.chip": 30, "twosetup.badge": 20,
    "nightsend.time": 10, "nightsend.toggle": 22, "nightsend.prompt": (1, 7), "nightsend.line": 30, "nightsend.tool": 30,
    "nightsend.done": 22,
    "assignlist.title": 24, "assignlist.rows": (2, 5), "assignlist.time": 6, "assignlist.text": 16, "assignlist.who": 6,
    "assignlist.ping": 30, "assignlist.pingFrom": 18, "assignlist.note": 24,
    "nightcheck.title": 24, "nightcheck.checks": (2, 4), "nightcheck.check": 30, "nightcheck.note": 30,
    "vibelist.title": 22, "vibelist.sub": 30, "vibelist.rows": (2, 5), "vibelist.row": 26, "vibelist.stamp": 14,
    "vibelist.chips": (0, 2), "vibelist.chip": 30,
    "shnscroll.time": 10, "shnscroll.task": 22, "shnscroll.tiles": (3, 8), "shnscroll.tile": 14, "shnscroll.chip": 30,
    "cablelink.steps": (2, 4), "cablelink.step": 28, "cablelink.from": 10, "cablelink.to": 10, "cablelink.done": 16,
    "cablelink.chips": (0, 2), "cablelink.chip": 32,
    "vibeprompt.toggle": 22, "vibeprompt.prompt": (1, 6), "vibeprompt.line": 30, "vibeprompt.knobs": (0, 3),
    "vibeprompt.label": 10, "vibeprompt.value": 14, "vibeprompt.tool": 30, "vibeprompt.open": 26,
    "finetags.title": 24, "finetags.tags": (2, 4), "finetags.tag": 32, "finetags.note": 30,
    "list.items": (2, 5), "list.text": 30, "list.sub": 40,
    "quote.quote": 110, "quote.by": 40, "quote.label": 24,
    "compare.items": (1, 4), "compare.title": 14, "compare.text": 30,
    "app.taps": 2, "cta.headline": 16,
    "stat.value": 8, "stat.label": 40, "stat.affix": 4,
    "code.lines": (2, 9), "code.line": 38, "code.file": 24, "code.highlights": (1, 3),
    "steps.steps": (2, 5), "steps.text": 26, "steps.sub": 36,
    "chart.bars": (2, 5), "chart.label": 10, "chart.affix": 4,
    "chat.prompt": (1, 7), "chat.line": 34, "chat.reply": (1, 5), "chat.replyLine": 34, "chat.app": 20,
    "title.lines": (1, 5), "title.line": 16, "title.tag": 24,
    "counter.label": 26, "counter.bubble": 22, "counter.meter": 24,
    "storybook.chapter": 20, "storybook.title": (1, 2), "storybook.titleLine": 22, "storybook.lines": (1, 5), "storybook.line": 62,
    "payoff.label": 22, "payoff.unit": 6, "payoff.note": 28,
    "outro.cards": (1, 2), "outro.tag": 16, "outro.text": 56, "outro.handle": 24,
    "lockscreen.time": 5, "lockscreen.date": 20, "lockscreen.notes": (1, 4), "lockscreen.app": 14, "lockscreen.text": 30,
    "nightlog.label": 22, "nightlog.end": 6, "nightlog.marks": (1, 6), "nightlog.stamp": 20,
    "toolrun.app": 20, "toolrun.ask": (1, 3), "toolrun.askLine": 30, "toolrun.tools": (1, 3), "toolrun.tool": 12,
    "toolrun.text": 28, "toolrun.chips": (0, 3), "toolrun.chip": 12, "toolrun.done": 28,
    "stickies.title": 24, "stickies.notes": (1, 3), "stickies.head": 12, "stickies.text": 48, "stickies.stamp": 16,
    "call.label": 22, "call.people": (1, 3), "call.person": 4, "call.note": 28,
    "voicenote.app": 20, "voicenote.lines": (1, 4), "voicenote.line": 34, "voicenote.reply": 28,
    "fridge.tag": 20, "fridge.items": (1, 6), "fridge.icon": 4, "fridge.name": 12, "fridge.bubble": 28,
    "battery.people": (1, 2), "battery.name": 8, "battery.sleep": 10, "battery.line": 30,
    "photochat.app": 20, "photochat.photo": 18, "photochat.extras": (0, 4), "photochat.extra": 14, "photochat.prompt": (1, 4), "photochat.line": 32,
    "mealboard.title": 24, "mealboard.meals": (1, 4), "mealboard.time": 10, "mealboard.icon": 4, "mealboard.name": 24, "mealboard.note": 18, "mealboard.ribbon": 24,
    "receipt.title": 20, "receipt.items": (1, 6), "receipt.name": 16, "receipt.note": 26,
    "budgetbar.label": 24, "budgetbar.parts": (1, 4), "budgetbar.name": 14, "budgetbar.note": 28,
    "povcard.pov": 26, "povcard.time": 8, "povcard.chips": (0, 3), "povcard.chip": 22,
    "bagspread.tag": 24, "bagspread.items": (3, 6), "bagspread.icon": 4, "bagspread.name": 14, "bagspread.shot": 14,
    "snapask.app": 20, "snapask.photo": 18, "snapask.prompt": (1, 5), "snapask.line": 32,
    "packcheck.app": 20, "packcheck.title": 26, "packcheck.haveHead": 18, "packcheck.have": (1, 6), "packcheck.haveItem": 16,
    "packcheck.missHead": 18, "packcheck.missing": (1, 4), "packcheck.missItem": 30,
    "nightmorning.head": 14, "nightmorning.items": (1, 4), "nightmorning.item": 20, "nightmorning.stamp": 16,
    "seesaw.line": 26, "seesaw.name": 8, "seesaw.blocks": (1, 4), "seesaw.block": 12, "seesaw.stamp": 16,
    "taskpile.tag": 24, "taskpile.tasks": (4, 9), "taskpile.icon": 4, "taskpile.name": 14, "taskpile.count": 14,
    "voicecup.app": 20, "voicecup.said": (1, 5), "voicecup.line": 46, "voicecup.chip": 22,
    "dutyboard.app": 20, "dutyboard.title": 26, "dutyboard.name": 8, "dutyboard.items": (1, 4), "dutyboard.item": 16,
    "dutyboard.together": (0, 2), "dutyboard.togetherItem": 22, "dutyboard.ask": 26,
    "sendshot.to": 14, "sendshot.caption": 22, "sendshot.reply": 20, "sendshot.react": 4, "sendshot.note": 28,
    "memjar.line": 26, "memjar.slips": (2, 5), "memjar.slip": 12, "memjar.fog": 20,
    "monthcal.title": 16, "monthcal.marks": (1, 4), "monthcal.icon": 4, "monthcal.label": 16, "monthcal.stamp": 16,
    "nightmic.app": 20, "nightmic.lines": (1, 5), "nightmic.line": 34, "nightmic.chip": 22,
    "letterfold.tag": 20, "letterfold.greet": 20, "letterfold.lines": (1, 5), "letterfold.line": 32, "letterfold.sign": 16, "letterfold.note": 28,
    "onehand.line": 26, "onehand.typed": 28, "onehand.chip": 20, "onehand.note": 20,
    "armmic.app": 20, "armmic.lines": (1, 5), "armmic.line": 34, "armmic.chip": 22, "armmic.safe": 26,
    "standup3.title": 22, "standup3.rows": (1, 3), "standup3.label": 10, "standup3.text": 26, "standup3.stamp": 14, "standup3.note": 28,
    "callread.title": 24, "callread.names": (1, 3), "callread.name": 8, "callread.lines": (1, 3), "callread.line": 26, "callread.react": 4, "callread.chip": 22,
    "askcard.ask": 22, "askcard.side": 10, "askcard.sign": 2, "askcard.note": 24,
    "shirtspot.tag": 20, "shirtspot.chips": (0, 3), "shirtspot.chip": 16, "shirtspot.spot": 18, "shirtspot.thought": 24,
    "splitflow.title": 10, "splitflow.tag": 14, "splitflow.lines": (1, 3), "splitflow.line": 24,
    "facegrid.line": 26, "facegrid.faces": (4, 12), "facegrid.track": 26, "facegrid.end": 10,
    "flagstack.title": 22, "flagstack.flags": (1, 4), "flagstack.text": 26, "flagstack.src": 16, "flagstack.banner": 16,
    "refcard.headline": 30, "refcard.refs": (1, 5), "refcard.name": 22, "refcard.detail": 30, "refcard.checked": 7, "refcard.chip": 28,
    "pediacard.tag": 20, "pediacard.lines": (1, 3), "pediacard.line": 52,
    "checkcry.ask": 22, "checkcry.checks": (1, 3), "checkcry.check": 16,
    "duskroom.time": 8, "duskroom.tag": 20, "duskroom.bubble": 20, "duskroom.chip": 24,
    "ruleof3.title": 14, "ruleof3.tiles": (1, 3), "ruleof3.big": 3, "ruleof3.label": 14, "ruleof3.note": 40, "ruleof3.src": 16,
    "cuebaby.line": 26, "cuebaby.cues": (2, 5), "cuebaby.cue": 16, "cuebaby.src": 16,
    "monthpath.line": 26, "monthpath.end": 14, "monthpath.note": 28, "monthpath.src": 16,
    "soothekit.title": 22, "soothekit.tools": (1, 3), "soothekit.text": 20, "soothekit.src": 16,
    "breakcard.tag": 22, "breakcard.steps": (1, 3), "breakcard.step": 28, "breakcard.warn": 22, "breakcard.src": 16,
    "alertladder.title": 22, "alertladder.tiers": (1, 2), "alertladder.label": 16, "alertladder.flags": (1, 3), "alertladder.text": 26, "alertladder.src": 16,
    "shelfrefs.headline": 30, "shelfrefs.books": (1, 5), "shelfrefs.name": 20, "shelfrefs.detail": 26, "shelfrefs.checked": 7, "shelfrefs.chip": 28,
    "swirlhook.tag": 22, "swirlhook.ask": 14,
    "feedscroll.thumbs": (1, 3), "feedscroll.title": 22, "feedscroll.views": 10, "feedscroll.bubble": 18, "feedscroll.chip": 24,
    "agegate.title": 24, "agegate.gates": (1, 2), "agegate.age": 20, "agegate.text": 20, "agegate.sub": 24, "agegate.src": 8, "agegate.note": 42,
    "swapcards.title": 24, "swapcards.cards": (1, 3), "swapcards.text": 16, "swapcards.sub": 22, "swapcards.src": 16,
    "lolacall.tag": 20, "lolacall.name": 10, "lolacall.src": 8,
    "pinboard.headline": 30, "pinboard.pins": (1, 4), "pinboard.name": 12, "pinboard.detail": 26, "pinboard.chip": 28,
    "stethnote.tag": 20, "stethnote.lines": (1, 3), "stethnote.line": 48,
    "hichook.tag": 22, "hichook.ask": 22,
    "threadhead.bubble": 16, "threadhead.chip": 28, "threadhead.label": 22,
    "normalnote.title": 22, "normalnote.items": (1, 3), "normalnote.text": 26, "normalnote.src": 14, "normalnote.timer": 34,
    "feedpause.title": 22, "feedpause.actions": (1, 4), "feedpause.text": 16, "feedpause.src": 16, "feedpause.tip": 30, "feedpause.tipSrc": 12,
    "sourcescan.title": 26, "sourcescan.names": (1, 3), "sourcescan.name": 12, "sourcescan.result": 28, "sourcescan.resultSrc": 24,
    "flagsplit.groups": (1, 2), "flagsplit.label": 20, "flagsplit.items": (1, 3), "flagsplit.text": 34, "flagsplit.src": 22,
    "refclip.headline": 30, "refclip.refs": (1, 6), "refclip.name": 22, "refclip.chip": 28,
    "armscard.tag": 20, "armscard.lines": (1, 3), "armscard.line": 52,
    "pathook.tag": 22, "pathook.ask": 24,
    "airbelly.title": 24, "airbelly.cause": 26, "airbelly.causeSrc": 12, "airbelly.chip": 30, "airbelly.signs": (1, 4), "airbelly.sign": 16, "airbelly.signsSrc": 12,
    "burphold.title": 22, "burphold.chips": (1, 3), "burphold.text": 30, "burphold.src": 14,
    "burpclock.title": 22, "burpclock.cards": (1, 2), "burpclock.card": 30, "burpclock.timer": 26, "burpclock.timerSrc": 14,
    "bikelegs.stamp": 18, "bikelegs.chips": (1, 4), "bikelegs.text": 30, "bikelegs.src": 12,
    "pediaalarm.label": 18, "pediaalarm.items": (1, 4), "pediaalarm.item": 36, "pediaalarm.src": 14, "pediaalarm.note": 72, "pediaalarm.noteSrc": 14,
    "tickrefs.headline": 30, "tickrefs.refs": (1, 6), "tickrefs.name": 22, "tickrefs.chip": 28,
    "wavebye.tag": 20, "wavebye.lines": (1, 3), "wavebye.line": 52,
    "heartnote.tag": 20, "heartnote.lines": (1, 3), "heartnote.line": 52, "heartnote.stamp": 14,
    "pagestuck.line": 26, "pagestuck.page": 3, "pagestuck.days": 3, "pagestuck.daysLabel": 14, "pagestuck.chip": 22, "pagestuck.note": 24,
    "cribside.app": 20, "cribside.prompt": (1, 4), "cribside.promptLine": 34, "cribside.photo": 18, "cribside.pick": 10, "cribside.chip": 22, "cribside.safe": 26,
    "explain3.title": 22, "explain3.points": (1, 3), "explain3.text": 26, "explain3.page": 3, "explain3.note": 28,
    "quizcard.title": 20, "quizcard.rounds": (1, 3), "quizcard.q": 30, "quizcard.a": 24, "quizcard.follow": 18, "quizcard.chip": 24,
    "aislewin.line": 26, "aislewin.sections": (3, 5), "aislewin.section": 14, "aislewin.chip": 22, "aislewin.note": 24,
    "listscraps.scraps": (2, 3), "listscraps.from": 16, "listscraps.items": (1, 3), "listscraps.item": 16, "listscraps.back": 28, "listscraps.chip": 26,
    "doormic.app": 20, "doormic.ask": (1, 4), "doormic.lines": (1, 4), "doormic.line": 32, "doormic.time": 8, "doormic.chip": 22, "doormic.safe": 26,
    "startlepov.tag": 22, "startlepov.ask": 26,
    "nightsearch.name": 12, "nightsearch.query": 30, "nightsearch.result": 20, "nightsearch.chip": 30,
    "moroname.name": 16, "moroname.aka": 34, "moroname.chip": 26, "moroname.chipSrc": 20, "moroname.steps": (1, 3), "moroname.step": 24,
    "triggertiles.title": 24, "triggertiles.tiles": (1, 3), "triggertiles.text": 26, "triggertiles.src": 18,
    "fadecurve.title": 24, "fadecurve.pins": (1, 3), "fadecurve.label": 22, "fadecurve.src": 14, "fadecurve.note": 28,
    "swaddlecheck.title": 26, "swaddlecheck.rows": (1, 4), "swaddlecheck.row": 36, "swaddlecheck.src": 14,
    "stoplight.title": 24, "stoplight.tiers": (1, 2), "stoplight.label": 20, "stoplight.items": (1, 3), "stoplight.item": 36, "stoplight.src": 30,
    "stamprefs.headline": 30, "stamprefs.refs": (1, 6), "stamprefs.name": 24, "stamprefs.chip": 28,
    "nightlight.tag": 20, "nightlight.lines": (1, 3), "nightlight.line": 52,
    "aislesort.title": 26, "aislesort.groups": (2, 5), "aislesort.name": 14, "aislesort.items": (1, 3), "aislesort.item": 14, "aislesort.note": 30,
    "shiftq.ask": 24, "shiftq.time": 8, "shiftq.who": 10, "shiftq.tie": 22,
    "bothup.cries": (1, 4), "bothup.cry": 8, "bothup.count": 18, "bothup.chip": 26,
    "couchmic.app": 20, "couchmic.ask": (1, 5), "couchmic.lines": (1, 4), "couchmic.line": 32, "couchmic.chip": 22, "couchmic.safe": 26,
    "shiftbar.title": 26, "shiftbar.hours": (4, 12), "shiftbar.name": 10, "shiftbar.shifts": (2, 4), "shiftbar.label": 14, "shiftbar.handoff": 16,
    "shiftbar.lines": (1, 3), "shiftbar.line": 30, "shiftbar.note": 30,
    "phonepeek.place": 22, "phonepeek.wait": 18, "phonepeek.session": 20, "phonepeek.lines": (1, 6), "phonepeek.line": 26, "phonepeek.chip": 26,
    "qrbeam.command": 24, "qrbeam.hint": 24, "qrbeam.session": 20, "qrbeam.chip": 26,
    "approvetap.session": 20, "approvetap.msg": 28, "approvetap.ask": 22, "approvetap.button": 8, "approvetap.steps": (1, 3),
    "approvetap.step": 26, "approvetap.attach": 18,
    "minutedial.tag": 22, "minutedial.big": 6, "minutedial.unit": 8, "minutedial.ask": 26,
    "matcry.name": 12, "matcry.chip": 30,
    "musclemap.title": 24, "musclemap.parts": (1, 3), "musclemap.text": 16, "musclemap.src": 18, "musclemap.chip": 26, "musclemap.chipSrc": 24,
    "tummyclock.title": 24, "tummyclock.steps": (1, 3), "tummyclock.label": 14, "tummyclock.text": 30, "tummyclock.src": 18,
    "trickgrid.title": 24, "trickgrid.cards": (1, 4), "trickgrid.text": 26, "trickgrid.src": 16, "trickgrid.note": 28,
    "awakerule.title": 24, "awakerule.rows": (1, 3), "awakerule.row": 32, "awakerule.src": 18,
    "headcheck.title": 26, "headcheck.label": 20, "headcheck.items": (1, 3), "headcheck.item": 34, "headcheck.src": 18, "headcheck.stamp": 22,
    "matrefs.headline": 30, "matrefs.refs": (1, 6), "matrefs.name": 26, "matrefs.chip": 28,
    "chesthug.tag": 20, "chesthug.lines": (1, 3), "chesthug.line": 52,
    "powdermyth.tag": 22, "powdermyth.ask": 24, "powdermyth.stamp": 16, "powdermyth.src": 22,
    "balotbaby.name": 12, "balotbaby.chip": 30,
    "sweatpore.title": 24, "sweatpore.steps": (1, 3), "sweatpore.step": 28, "sweatpore.chip": 40, "sweatpore.chipSrc": 20,
    "rashmap.title": 24, "rashmap.spots": (1, 5), "rashmap.text": 14, "rashmap.src": 18, "rashmap.chip": 30, "rashmap.chipSrc": 20,
    "hotdraft.headline": 44, "hotdraft.to": 14, "hotdraft.last": 24, "hotdraft.draft": (1, 3), "hotdraft.line": 26, "hotdraft.stamp": 12, "hotdraft.chip": 22,
    "sinkstack.title": 24, "sinkstack.clock": 8, "sinkstack.meters": (1, 2), "sinkstack.name": 10, "sinkstack.chip": 30,
    "pastecalm.app": 12, "pastecalm.steps": (2, 3), "pastecalm.step": 14, "pastecalm.ask": (1, 4), "pastecalm.paste": (1, 3),
    "pastecalm.line": 30, "pastecalm.note": 24,
    "tonedial.tag": 18, "tonedial.before": 30, "tonedial.to": 14, "tonedial.after": (2, 4), "tonedial.line": 30,
    "tonedial.note": 30, "tonedial.reply": 18,
    "deskpile.headline": 44, "deskpile.folders": (2, 4), "deskpile.name": 12, "deskpile.icon": 4, "deskpile.unit": 12, "deskpile.chip": 30,
    "searchtabs.tag": 18, "searchtabs.query": 30, "searchtabs.sites": (2, 4), "searchtabs.site": 20, "searchtabs.note": 30,
    "micplan.app": 12, "micplan.lines": (2, 10), "micplan.line": 30, "micplan.note": 24,
    "datetrail.tag": 18, "datetrail.stops": (2, 4), "datetrail.time": 8, "datetrail.text": 26, "datetrail.note": 30,
    "qflip.title": 24, "qflip.cards": (2, 3), "qflip.card": 40, "qflip.note": 30,
    "fridgenote.headline": 44, "fridgenote.title": 18, "fridgenote.rows": (2, 4), "fridgenote.row": 22, "fridgenote.stamp": 14, "fridgenote.chip": 26,
    "lolabuzz.name": 12, "lolabuzz.where": 20, "lolabuzz.msgs": (2, 4), "lolabuzz.msg": 28, "lolabuzz.chip": 28,
    "walkmic.chip": 18, "walkmic.app": 12, "walkmic.spots": (2, 4), "walkmic.name": 14, "walkmic.ask": (1, 4), "walkmic.lines": (0, 6),
    "walkmic.line": 30, "walkmic.safe": 24,
    "sitsheet.tag": 18, "sitsheet.title": 26, "sitsheet.sections": (2, 3), "sitsheet.head": 22, "sitsheet.rows": (1, 3), "sitsheet.row": 30,
    "sitsheet.note": 32, "sitsheet.shot": 28,
    "whovoice.ask": 30, "whovoice.file": 20, "whovoice.len": 6, "whovoice.answer": 14, "whovoice.chips": (1, 2), "whovoice.chip": 28,
    "napdesk.time": 10, "napdesk.task": 18, "napdesk.due": 20, "napdesk.name": 10, "napdesk.chip": 30,
    "connplug.title": 20, "connplug.search": 16, "connplug.rows": (2, 4), "connplug.row": 16, "connplug.button": 10,
    "connplug.signin": 26, "connplug.from": 10, "connplug.done": 16, "connplug.chips": (0, 2), "connplug.chip": 30,
    "scriptvoice.toggle": 20, "scriptvoice.prompt": (1, 6), "scriptvoice.line": 30, "scriptvoice.script": (1, 3), "scriptvoice.tool": 26,
    "scriptvoice.link": 26,
    "hopcut.title": 24, "hopcut.old": (2, 5), "hopcut.step": 10, "hopcut.new": 26, "hopcut.notes": (0, 3), "hopcut.note": 32,
    "coolkit.title": 24, "coolkit.rows": (1, 3), "coolkit.text": 30, "coolkit.src": 18,
    "skipshelf.title": 24, "skipshelf.items": (1, 3), "skipshelf.text": 28, "skipshelf.why": 30, "skipshelf.whySrc": 20,
    "rashtiers.title": 24, "rashtiers.note": 44, "rashtiers.noteSrc": 16, "rashtiers.tiers": (1, 2), "rashtiers.label": 20,
    "rashtiers.src": 28, "rashtiers.items": (1, 4), "rashtiers.item": 38,
    "sampayrefs.headline": 30, "sampayrefs.refs": (1, 4), "sampayrefs.name": 18, "sampayrefs.sub": 20, "sampayrefs.chip": 28,
    "breezecard.tag": 20, "breezecard.lines": (1, 3), "breezecard.line": 52,
    "diaperpeek.tag": 22, "diaperpeek.ask": 22, "diaperpeek.note": 26,
    "changemat.name": 12, "changemat.chip": 30,
    "daystrip.title": 24, "daystrip.steps": (2, 3), "daystrip.label": 16, "daystrip.text": 28, "daystrip.src": 22, "daystrip.chip": 24,
    "milkpair.title": 24, "milkpair.sides": (2, 2), "milkpair.label": 12, "milkpair.lines": (1, 2), "milkpair.line": 28, "milkpair.src": 22,
    "swatchfan.title": 24, "swatchfan.chips": (1, 3), "swatchfan.text": 10, "swatchfan.src": 34, "swatchfan.note": 34, "swatchfan.noteSrc": 20,
    "swatchfan.tip": 30, "swatchfan.tipSrc": 20,
    "alarmswatch.title": 24, "alarmswatch.label": 20, "alarmswatch.src": 24, "alarmswatch.swatches": (1, 3), "alarmswatch.text": 30,
    "alarmswatch.talk": 34, "alarmswatch.talkLabel": 20, "alarmswatch.talkSrc": 26,
    "wipesrefs.headline": 30, "wipesrefs.refs": (1, 5), "wipesrefs.name": 18, "wipesrefs.sub": 20, "wipesrefs.chip": 28,
    "cleancard.tag": 20, "cleancard.lines": (1, 3), "cleancard.line": 52,
    "stumphook.tag": 22, "stumphook.ask": 22, "stumphook.stamp": 20, "stumphook.note": 26,
    "cordworry.name": 12, "cordworry.chip": 30,
    "airfold.title": 24, "airfold.rows": (1, 3), "airfold.text": 30, "airfold.src": 26,
    "spongebath.title": 24, "spongebath.tips": (1, 3), "spongebath.text": 32, "spongebath.src": 26,
    "stumpdays.title": 24, "stumpdays.marks": (2, 3), "stumpdays.label": 10, "stumpdays.text": 22, "stumpdays.src": 26,
    "stumpdays.note": 34, "stumpdays.noteSrc": 26,
    "navelalarm.title": 24, "navelalarm.label": 20, "navelalarm.rows": (1, 5), "navelalarm.text": 30, "navelalarm.src": 26,
    "navelalarm.talk": 40, "navelalarm.talkLabel": 20, "navelalarm.talkSrc": 26,
    "kitrefs.headline": 30, "kitrefs.refs": (1, 5), "kitrefs.name": 18, "kitrefs.sub": 20, "kitrefs.chip": 28,
    "navelcard.tag": 20, "navelcard.lines": (1, 3), "navelcard.line": 52,
    "toothmyth.tag": 22, "toothmyth.ask": 24, "toothmyth.stamp": 14, "toothmyth.note": 30,
    "droolbib.name": 12, "droolbib.chip": 32,
    "toothtime.title": 24, "toothtime.marks": (2, 3), "toothtime.label": 12, "toothtime.text": 26, "toothtime.src": 26,
    "nocause.title": 24, "nocause.items": (1, 2), "nocause.text": 14, "nocause.src": 26, "nocause.note": 34,
    "gumsigns.title": 24, "gumsigns.signs": (2, 5), "gumsigns.text": 22, "gumsigns.src": 26,
    "coolring.title": 24, "coolring.tips": (1, 4), "coolring.text": 32, "coolring.src": 26,
    "toothalarm.title": 24, "toothalarm.label": 20, "toothalarm.rows": (1, 4), "toothalarm.text": 30, "toothalarm.src": 26,
    "toothalarm.talk": 40, "toothalarm.talkLabel": 20, "toothalarm.talkSrc": 26,
    "toothrefs.headline": 30, "toothrefs.refs": (1, 5), "toothrefs.name": 18, "toothrefs.sub": 20, "toothrefs.chip": 28,
    "smilecard.tag": 20, "smilecard.lines": (1, 3), "smilecard.line": 52,
    "zerodrop.tag": 22, "zerodrop.ask": 24, "zerodrop.big": 4, "zerodrop.label": 32, "zerodrop.note": 30,
    "lolacup.name": 12, "lolacup.chip": 32, "lolacup.stop": 28,
    "milkfill.title": 26, "milkfill.pct": 6, "milkfill.pctLabel": 26, "milkfill.nos": (1, 3), "milkfill.text": 10, "milkfill.src": 40,
    "eggtummy.title": 24, "eggtummy.egg": 32, "eggtummy.fill": 34, "eggtummy.warn": 36, "eggtummy.src": 30,
    "scoopcheck.title": 24, "scoopcheck.rules": (1, 3), "scoopcheck.text": 30, "scoopcheck.src": 26,
    "sunswitch.title": 24, "sunswitch.cards": (2, 2), "sunswitch.label": 14, "sunswitch.text": 48, "sunswitch.src": 16,
    "cupday.title": 24, "cupday.month": 12, "cupday.steps": (1, 3), "cupday.text": 26, "cupday.src": 30,
    "wetalarm.title": 26, "wetalarm.label": 20, "wetalarm.rows": (1, 4), "wetalarm.text": 30, "wetalarm.src": 26,
    "wetalarm.er": 48, "wetalarm.erLabel": 20, "wetalarm.erSrc": 26,
    "jugrefs.headline": 30, "jugrefs.refs": (1, 5), "jugrefs.name": 18, "jugrefs.sub": 20, "jugrefs.chip": 28,
    "bottlecard.tag": 20, "bottlecard.lines": (1, 3), "bottlecard.line": 52,
    "eyeq.tag": 22, "eyeq.ask": 24, "eyeq.label": 30, "eyeq.note": 32,
    "crossnap.name": 12, "crossnap.chip": 32, "crossnap.stop": 28,
    "eyelearn.title": 24, "eyelearn.steps": (1, 3), "eyelearn.text": 30, "eyelearn.src": 40,
    "foldpeek.title": 24, "foldpeek.look": 20, "foldpeek.real": 20, "foldpeek.why": 34, "foldpeek.src": 44,
    "whycheck.title": 26, "whycheck.rows": (1, 3), "whycheck.text": 40, "whycheck.src": 30,
    "eyealarm.title": 30, "eyealarm.label": 20, "eyealarm.rows": (1, 3), "eyealarm.text": 36, "eyealarm.src": 26,
    "eyealarm.er": 40, "eyealarm.erLabel": 20, "eyealarm.erSrc": 26,
    "eyerefs.headline": 30, "eyerefs.refs": (1, 5), "eyerefs.name": 18, "eyerefs.sub": 20, "eyerefs.chip": 28,
    "peekcard.tag": 20, "peekcard.lines": (1, 3), "peekcard.line": 52,
    "spotq.tag": 22, "spotq.ask": 24, "spotq.label": 30, "spotq.note": 32,
    "chestnap.name": 12, "chestnap.chip": 32, "chestnap.stop": 28,
    "skullmap.title": 24, "skullmap.rows": (1, 3), "skullmap.text": 34, "skullmap.src": 40,
    "pulsefeel.title": 24, "pulsefeel.rows": (1, 3), "pulsefeel.text": 36, "pulsefeel.src": 40,
    "spotclose.title": 24, "spotclose.cards": (1, 2), "spotclose.label": 14, "spotclose.text": 26, "spotclose.src": 40,
    "domealarm.title": 30, "domealarm.label": 20, "domealarm.rows": (1, 3), "domealarm.text": 34, "domealarm.src": 30,
    "domealarm.er": 48, "domealarm.erLabel": 20, "domealarm.erSrc": 30,
    "bonnetrefs.headline": 30, "bonnetrefs.refs": (1, 5), "bonnetrefs.name": 18, "bonnetrefs.sub": 20, "bonnetrefs.chip": 28,
    "palmcard.tag": 20, "palmcard.lines": (1, 3), "palmcard.line": 52,
    "breathq.tag": 22, "breathq.ask": 24, "breathq.label": 30, "breathq.note": 32,
    "cribwatch.name": 12, "cribwatch.clock": 8, "cribwatch.chip": 32, "cribwatch.stop": 28,
    "pausewave.title": 24, "pausewave.rows": (1, 3), "pausewave.text": 34, "pausewave.src": 40, "pausewave.pause": 12,
    "noisecheck.title": 26, "noisecheck.tiles": (2, 4), "noisecheck.text": 22, "noisecheck.src": 40,
    "calmcheck.title": 24, "calmcheck.rows": (1, 3), "calmcheck.text": 34, "calmcheck.src": 40,
    "lungalarm.title": 30, "lungalarm.label": 20, "lungalarm.rows": (1, 4), "lungalarm.text": 32, "lungalarm.src": 34,
    "lungalarm.note": 40, "lungalarm.noteLabel": 22, "lungalarm.noteSrc": 30,
    "mobilerefs.headline": 30, "mobilerefs.refs": (1, 5), "mobilerefs.name": 18, "mobilerefs.sub": 20, "mobilerefs.chip": 28,
    "breathcard.tag": 20, "breathcard.lines": (1, 3), "breathcard.line": 52,
    "flatq.tag": 22, "flatq.ask": 24, "flatq.label": 30, "flatq.note": 30,
    "crownpat.name": 12, "crownpat.chip": 32, "crownpat.stop": 28,
    "platemap.title": 24, "platemap.rows": (1, 3), "platemap.text": 34, "platemap.src": 40,
    "pillowx.title": 24, "pillowx.stamp": 14, "pillowx.rows": (1, 3), "pillowx.text": 34, "pillowx.src": 40,
    "turnweek.title": 26, "turnweek.tiles": (2, 4), "turnweek.text": 24, "turnweek.note": 32, "turnweek.src": 40,
    "tiltflag.title": 30, "tiltflag.label": 22, "tiltflag.rows": (1, 4), "tiltflag.text": 42, "tiltflag.src": 34,
    "quiltrefs.headline": 30, "quiltrefs.refs": (1, 5), "quiltrefs.name": 18, "quiltrefs.sub": 20, "quiltrefs.chip": 28,
    "cuddlecard.tag": 20, "cuddlecard.lines": (1, 3), "cuddlecard.line": 52,
    "sabinila.tag": 22, "sabinila.ask": 26,
    "downup.title": 24, "downup.rows": (2, 2), "downup.text": 20, "downup.note": 30,
    "crymeter.title": 24, "crymeter.rows": (1, 3), "crymeter.text": 36, "crymeter.src": 8, "crymeter.blank": 20,
    "bigverdict.ask": 26, "bigverdict.label": 60, "bigverdict.src": 40,
    "cribbreak.title": 28, "cribbreak.rows": (1, 3), "cribbreak.text": 34, "cribbreak.warn": 28, "cribbreak.src": 40,
    "crytalk.title": 30, "crytalk.groups": (2, 2), "crytalk.label": 22, "crytalk.rows": (1, 2), "crytalk.text": 34, "crytalk.src": 34,
    "verdictrefs.headline": 30, "verdictrefs.refs": (1, 3), "verdictrefs.name": 18, "verdictrefs.sub": 20, "verdictrefs.chip": 28,
    "lolahug.tag": 20, "lolahug.lines": (1, 3), "lolahug.line": 52,
    "ulanq.tag": 22, "ulanq.ask": 26,
    "rainpane.title": 24, "rainpane.rows": (2, 2), "rainpane.text": 20, "rainpane.note": 30,
    "dropscope.title": 24, "dropscope.rows": (1, 3), "dropscope.text": 34, "dropscope.src": 12, "dropscope.blank": 20,
    "splashstamp.ask": 26, "splashstamp.label": 60, "splashstamp.src": 40,
    "sinksuds.title": 28, "sinksuds.rows": (1, 3), "sinksuds.text": 34, "sinksuds.warn": 34, "sinksuds.src": 40,
    "umbreltier.title": 30, "umbreltier.groups": (2, 3), "umbreltier.label": 22, "umbreltier.rows": (1, 2), "umbreltier.text": 38, "umbreltier.src": 40,
    "puddlerefs.headline": 30, "puddlerefs.refs": (1, 3), "puddlerefs.name": 18, "puddlerefs.sub": 20, "puddlerefs.chip": 28,
    "payongcard.tag": 20, "payongcard.lines": (1, 3), "payongcard.line": 52,
    "bumpcount.tag": 22, "bumpcount.ask": 24, "bumpcount.big": 5, "bumpcount.label": 32, "bumpcount.note": 30,
    "mirrorpeek.name": 12, "mirrorpeek.chip": 32, "mirrorpeek.stop": 28,
    "twinbumps.title": 24, "twinbumps.cards": (2, 2), "twinbumps.name": 14, "twinbumps.rows": (1, 3), "twinbumps.text": 20, "twinbumps.src": 40,
    "bumpclock.title": 24, "bumpclock.bars": (1, 3), "bumpclock.name": 12, "bumpclock.label": 30, "bumpclock.note": 30, "bumpclock.src": 40,
    "dodont.title": 24, "dodont.dos": (1, 3), "dodont.donts": (1, 3), "dodont.text": 30, "dodont.note": 34, "dodont.src": 40,
    "skinladder.title": 30, "skinladder.groups": (2, 3), "skinladder.label": 22, "skinladder.rows": (1, 3), "skinladder.text": 36, "skinladder.src": 46,
    "soaprefs.headline": 30, "soaprefs.refs": (1, 4), "soaprefs.name": 18, "soaprefs.sub": 20, "soaprefs.chip": 28,
    "kisscard.tag": 20, "kisscard.lines": (1, 3), "kisscard.line": 52,
    "andq.tag": 22, "andq.ask": 26,
    "walkwhy.title": 24, "walkwhy.rows": (2, 2), "walkwhy.text": 22, "walkwhy.note": 32,
    "walkcheck.title": 24, "walkcheck.rows": (1, 3), "walkcheck.text": 30, "walkcheck.src": 12, "walkcheck.blank": 20,
    "walkhazard.title": 26, "walkhazard.tiles": (4, 4), "walkhazard.text": 14, "walkhazard.warn": 34, "walkhazard.src": 40,
    "walkstamp.ask": 26, "walkstamp.label": 60, "walkstamp.src": 40,
    "walkswap.title": 26, "walkswap.rows": (1, 3), "walkswap.text": 32, "walkswap.warn": 34, "walkswap.src": 40,
    "walktier.title": 30, "walktier.groups": (2, 3), "walktier.label": 22, "walktier.rows": (1, 2), "walktier.text": 34, "walktier.src": 40,
    "wheelrefs.headline": 30, "wheelrefs.refs": (1, 3), "wheelrefs.name": 18, "wheelrefs.sub": 20, "wheelrefs.chip": 28,
    "walkcard.tag": 20, "walkcard.lines": (1, 3), "walkcard.line": 52,
    "flakepov.tag": 12, "flakepov.ask": 24, "flakepov.stop": 28, "flakepov.note": 30,
    "towelhair.name": 12, "towelhair.chip": 32, "towelhair.stop": 28,
    "capnamed.title": 24, "capnamed.name": 16, "capnamed.stat": 5, "capnamed.statLabel": 26, "capnamed.nots": (1, 3), "capnamed.text": 22, "capnamed.note": 30, "capnamed.src": 40,
    "softbrush.title": 24, "softbrush.steps": (2, 3), "softbrush.text": 34, "softbrush.src": 40,
    "nopickx.title": 24, "nopickx.donts": (1, 3), "nopickx.text": 30, "nopickx.note": 34, "nopickx.hair": 34, "nopickx.src": 40,
    "hairgrow.title": 24, "hairgrow.stages": (3, 3), "hairgrow.text": 18, "hairgrow.note": 36, "hairgrow.src": 40,
    "capflags.title": 30, "capflags.groups": (2, 3), "capflags.label": 22, "capflags.rows": (1, 3), "capflags.text": 36, "capflags.src": 46,
    "combrefs.headline": 30, "combrefs.refs": (1, 4), "combrefs.name": 18, "combrefs.sub": 20, "combrefs.chip": 28,
    "brushcard.tag": 20, "brushcard.lines": (1, 3), "brushcard.line": 52,
    "tintq.tag": 12, "tintq.ask": 24, "tintq.chip": 38,
    "lolawindow.name": 12, "lolawindow.chip": 32, "lolawindow.stop": 28,
    "bilidown.title": 24, "bilidown.name": 24, "bilidown.day": 10, "bilidown.zones": (2, 4), "bilidown.text": 10, "bilidown.note": 30, "bilidown.src": 40,
    "lightlook.title": 24, "lightlook.looks": (2, 3), "lightlook.text": 38, "lightlook.note": 32, "lightlook.src": 40,
    "sunnope.title": 24, "sunnope.quote": 60, "sunnope.note": 34, "sunnope.src": 40,
    "feedclock.title": 24, "feedclock.count": 6, "feedclock.countLabel": 16, "feedclock.chip": 28, "feedclock.src": 40,
    "tintflags.title": 30, "tintflags.groups": (2, 3), "tintflags.label": 22, "tintflags.rows": (1, 3), "tintflags.text": 38, "tintflags.src": 46,
    "lamprefs.headline": 30, "lamprefs.refs": (1, 4), "lamprefs.name": 18, "lamprefs.sub": 20, "lamprefs.chip": 28,
    "glowcard.tag": 20, "glowcard.lines": (1, 3), "glowcard.line": 52,
    "dilaq.tag": 12, "dilaq.ask": 24, "dilaq.opts": (2, 2), "dilaq.opt": 14, "dilaq.chip": 30,
    "dilapov.name": 12, "dilapov.chip": 28, "dilapov.stop": 28,
    "dilavs.title": 26, "dilavs.cards": (2, 2), "dilavs.label": 14, "dilavs.rows": (1, 3), "dilavs.text": 24, "dilavs.src": 40,
    "dilawipe.title": 28, "dilawipe.text": 30, "dilawipe.note": 32, "dilawipe.src": 40,
    "dilawhy.title": 26, "dilawhy.big": 24, "dilawhy.rows": (1, 4), "dilawhy.text": 32, "dilawhy.src": 40,
    "dilamom.title": 26, "dilamom.rows": (1, 4), "dilamom.text": 32, "dilamom.src": 40,
    "dilatiers.title": 30, "dilatiers.groups": (1, 3), "dilatiers.label": 22, "dilatiers.rows": (1, 3), "dilatiers.text": 34, "dilatiers.src": 46,
    "dilarefs.headline": 30, "dilarefs.refs": (1, 4), "dilarefs.name": 18, "dilarefs.sub": 20, "dilarefs.chip": 28,
    "dilacard.tag": 20, "dilacard.lines": (1, 3), "dilacard.line": 52,
    "tbiq.tag": 22, "tbiq.ask": 30,
    "tbiwhy.title": 24, "tbiwhy.rows": (2, 2), "tbiwhy.text": 22, "tbiwhy.note": 30,
    "tbicheck.title": 24, "tbicheck.rows": (1, 3), "tbicheck.text": 32, "tbicheck.src": 12, "tbicheck.blank": 20,
    "tbivs.title": 24, "tbivs.strips": (2, 2), "tbivs.label": 16, "tbivs.note": 24, "tbivs.tag": 22, "tbivs.closing": 40,
    "tbistamp.ask": 30, "tbistamp.label": 44, "tbistamp.src": 40,
    "tbido.title": 22, "tbido.rows": (1, 3), "tbido.text": 34, "tbido.src": 40,
    "tbitier.title": 22, "tbitier.groups": (1, 2), "tbitier.label": 22, "tbitier.rows": (1, 3), "tbitier.text": 40, "tbitier.src": 40,
    "tbirefs.headline": 30, "tbirefs.refs": (1, 4), "tbirefs.name": 18, "tbirefs.sub": 22, "tbirefs.chip": 28,
    "tbicard.tag": 20, "tbicard.lines": (1, 3), "tbicard.line": 52,
    "tgtq.tag": 22, "tgtq.ask": 30,
    "tgtwhy.title": 24, "tgtwhy.rows": (2, 2), "tgtwhy.text": 22, "tgtwhy.note": 30,
    "tgtcheck.title": 24, "tgtcheck.rows": (1, 3), "tgtcheck.text": 32, "tgtcheck.src": 12, "tgtcheck.blank": 20,
    "tgthours.title": 24, "tgthours.strips": (2, 2), "tgthours.label": 16, "tgthours.note": 24, "tgthours.tag": 22, "tgthours.closing": 40,
    "tgtstamp.ask": 30, "tgtstamp.label": 44, "tgtstamp.src": 40,
    "tgtdo.title": 22, "tgtdo.rows": (1, 3), "tgtdo.text": 34, "tgtdo.src": 40,
    "tgttier.title": 22, "tgttier.groups": (1, 2), "tgttier.label": 22, "tgttier.rows": (1, 3), "tgttier.text": 40, "tgttier.src": 40,
    "tgtrefs.headline": 30, "tgtrefs.refs": (1, 4), "tgtrefs.name": 18, "tgtrefs.sub": 22, "tgtrefs.chip": 28,
    "tgtcard.tag": 20, "tgtcard.lines": (1, 3), "tgtcard.line": 52,
    "algq.tag": 22, "algq.ask": 30,
    "algwhy.title": 24, "algwhy.rows": (2, 2), "algwhy.text": 22, "algwhy.note": 30,
    "algcheck.title": 24, "algcheck.rows": (1, 3), "algcheck.text": 32, "algcheck.src": 12, "algcheck.blank": 20,
    "algday.title": 24, "algday.strips": (2, 2), "algday.label": 16, "algday.note": 24, "algday.tag": 22, "algday.closing": 40,
    "algstamp.ask": 30, "algstamp.label": 44, "algstamp.src": 40,
    "algdo.title": 22, "algdo.rows": (1, 3), "algdo.text": 34, "algdo.src": 40,
    "algtier.title": 22, "algtier.groups": (1, 3), "algtier.label": 22, "algtier.rows": (1, 3), "algtier.text": 40, "algtier.src": 40,
    "algrefs.headline": 30, "algrefs.refs": (1, 4), "algrefs.name": 18, "algrefs.sub": 22, "algrefs.chip": 28,
    "algcard.tag": 20, "algcard.lines": (1, 3), "algcard.line": 52,
    "lmgq.tag": 22, "lmgq.ask": 28,
    "lmgwhy.title": 24, "lmgwhy.rows": (2, 2), "lmgwhy.text": 22, "lmgwhy.note": 30,
    "lmgcheck.title": 24, "lmgcheck.rows": (1, 3), "lmgcheck.text": 30, "lmgcheck.src": 12, "lmgcheck.blank": 20,
    "lmgfeel.title": 24, "lmgfeel.rows": (1, 3), "lmgfeel.text": 34, "lmgfeel.src": 10, "lmgfeel.note": 40,
    "lmgstamp.ask": 28, "lmgstamp.label": 40, "lmgstamp.src": 40,
    "lmgdo.title": 26, "lmgdo.rows": (1, 3), "lmgdo.text": 40, "lmgdo.src": 40,
    "lmgtier.title": 30, "lmgtier.groups": (1, 2), "lmgtier.label": 22, "lmgtier.rows": (1, 3), "lmgtier.text": 44, "lmgtier.src": 40,
    "lmgrefs.headline": 30, "lmgrefs.refs": (1, 4), "lmgrefs.name": 18, "lmgrefs.sub": 22, "lmgrefs.chip": 28,
    "lmgcard.tag": 20, "lmgcard.lines": (1, 3), "lmgcard.line": 52,
    "skgq.tag": 22, "skgq.ask": 28,
    "skgwhy.title": 24, "skgwhy.rows": (2, 2), "skgwhy.text": 22, "skgwhy.note": 30,
    "skgcheck.title": 24, "skgcheck.rows": (1, 3), "skgcheck.text": 30, "skgcheck.src": 12, "skgcheck.blank": 20,
    "skgage.title": 24, "skgage.stops": (2, 3), "skgage.age": 8, "skgage.text": 24, "skgage.src": 10, "skgage.note": 34,
    "skgstamp.ask": 28, "skgstamp.label": 40, "skgstamp.src": 40,
    "skgdo.title": 26, "skgdo.rows": (1, 3), "skgdo.text": 46, "skgdo.src": 40,
    "skgtier.title": 30, "skgtier.label": 24, "skgtier.rows": (1, 4), "skgtier.text": 34, "skgtier.src": 40,
    "skgrefs.headline": 30, "skgrefs.refs": (1, 4), "skgrefs.name": 18, "skgrefs.sub": 22, "skgrefs.chip": 28,
    "skgcard.tag": 20, "skgcard.lines": (1, 3), "skgcard.line": 52,
    "sakq.tag": 22, "sakq.ask": 28,
    "sakwhy.title": 24, "sakwhy.rows": (2, 2), "sakwhy.text": 22, "sakwhy.note": 30,
    "sakcheck.title": 24, "sakcheck.rows": (1, 3), "sakcheck.text": 30, "sakcheck.src": 12, "sakcheck.blank": 20,
    "sakshield.title": 26, "sakshield.items": (2, 2), "sakshield.text": 20, "sakshield.src": 14, "sakshield.note": 36,
    "sakstamp.ask": 28, "sakstamp.label": 40, "sakstamp.src": 40,
    "sakdo.title": 26, "sakdo.rows": (1, 4), "sakdo.text": 32, "sakdo.src": 40,
    "saktier.title": 30, "saktier.groups": (1, 3), "saktier.label": 24, "saktier.rows": (1, 3), "saktier.text": 32, "saktier.src": 40,
    "sakrefs.headline": 30, "sakrefs.refs": (1, 4), "sakrefs.name": 18, "sakrefs.sub": 22, "sakrefs.chip": 28,
    "sakcard.tag": 20, "sakcard.lines": (1, 3), "sakcard.line": 52,
    "tngq.tag": 22, "tngq.ask": 28,
    "tngwhy.title": 24, "tngwhy.rows": (2, 2), "tngwhy.text": 22, "tngwhy.note": 30,
    "tngcheck.title": 24, "tngcheck.rows": (1, 3), "tngcheck.text": 30, "tngcheck.src": 12, "tngcheck.blank": 20,
    "tngrisk.title": 26, "tngrisk.items": (2, 2), "tngrisk.text": 20, "tngrisk.src": 14, "tngrisk.note": 36,
    "tngstamp.ask": 28, "tngstamp.label": 40, "tngstamp.src": 40,
    "tnghold.title": 26, "tnghold.rows": (1, 4), "tnghold.text": 32, "tnghold.src": 40,
    "tngtier.title": 30, "tngtier.groups": (1, 3), "tngtier.label": 24, "tngtier.rows": (1, 3), "tngtier.text": 32, "tngtier.src": 40,
    "tngrefs.headline": 30, "tngrefs.refs": (1, 4), "tngrefs.name": 18, "tngrefs.sub": 22, "tngrefs.chip": 28,
    "tngcard.tag": 20, "tngcard.lines": (1, 3), "tngcard.line": 52,
    "cerq.tag": 22, "cerq.ask": 28,
    "cerwhy.title": 24, "cerwhy.rows": (2, 2), "cerwhy.text": 22, "cerwhy.note": 30,
    "cercheck.title": 24, "cercheck.rows": (1, 3), "cercheck.text": 30, "cercheck.src": 12, "cercheck.blank": 20,
    "cerrisk.title": 26, "cerrisk.items": (2, 2), "cerrisk.text": 20, "cerrisk.src": 14, "cerrisk.note": 36,
    "cerstamp.ask": 28, "cerstamp.label": 40, "cerstamp.src": 40,
    "cerdo.title": 26, "cerdo.rows": (1, 4), "cerdo.text": 32, "cerdo.src": 40,
    "certier.title": 30, "certier.groups": (1, 3), "certier.label": 24, "certier.rows": (1, 3), "certier.text": 32, "certier.src": 40,
    "cerrefs.headline": 30, "cerrefs.refs": (1, 4), "cerrefs.name": 18, "cerrefs.sub": 22, "cerrefs.chip": 28,
    "cercard.tag": 20, "cercard.lines": (1, 3), "cercard.line": 52,
    "sapatq.tag": 12, "sapatq.ask": 24, "sapatq.checks": (3, 3), "sapatq.check": 12, "sapatq.chip": 30,
    "sapatpov.name": 12, "sapatpov.chip": 28, "sapatpov.stop": 28,
    "sapatcue.title": 26, "sapatcue.cues": (1, 4), "sapatcue.text": 26, "sapatcue.late": 30, "sapatcue.full": (1, 3), "sapatcue.chip": 18, "sapatcue.src": 40,
    "sapatfeed.title": 26, "sapatfeed.big": 10, "sapatfeed.rows": (1, 3), "sapatfeed.text": 30, "sapatfeed.src": 40,
    "sapatdiaper.title": 26, "sapatdiaper.days": (2, 3), "sapatdiaper.label": 10, "sapatdiaper.note": 18, "sapatdiaper.pee": 30, "sapatdiaper.src": 40,
    "sapatweigh.title": 26, "sapatweigh.dip": 12, "sapatweigh.flag": 12, "sapatweigh.rows": (1, 3), "sapatweigh.text": 32, "sapatweigh.src": 40,
    "sapattiers.title": 30, "sapattiers.groups": (1, 3), "sapattiers.label": 22, "sapattiers.rows": (1, 3), "sapattiers.text": 34, "sapattiers.src": 46,
    "sapatrefs.headline": 30, "sapatrefs.refs": (1, 4), "sapatrefs.name": 18, "sapatrefs.sub": 20, "sapatrefs.chip": 28,
    "sapatcard.tag": 20, "sapatcard.lines": (1, 3), "sapatcard.line": 52,
    "sldq.tag": 16, "sldq.ask": 26, "sldq.chip": 30,
    "sldpov.name": 12, "sldpov.chip": 32, "sldpov.stop": 28,
    "sldage.title": 26, "sldage.stops": (3, 3), "sldage.label": 12, "sldage.rows": (1, 3), "sldage.text": 40, "sldage.src": 40,
    "sldsigns.title": 26, "sldsigns.stat": 26, "sldsigns.rows": (1, 4), "sldsigns.text": 32, "sldsigns.src": 40,
    "sldvs.title": 26, "sldvs.label": 14, "sldvs.rows": (1, 3), "sldvs.text": 24, "sldvs.src": 40,
    "sldfirst.title": 26, "sldfirst.rows": (1, 4), "sldfirst.text": 36, "sldfirst.src": 40,
    "sldtier.title": 30, "sldtier.groups": (1, 3), "sldtier.label": 22, "sldtier.rows": (1, 3), "sldtier.text": 30, "sldtier.src": 46,
    "sldrefs.headline": 30, "sldrefs.refs": (1, 4), "sldrefs.name": 18, "sldrefs.sub": 20, "sldrefs.chip": 28,
    "sldcard.tag": 20, "sldcard.lines": (1, 3), "sldcard.line": 52,
    "heleq.tag": 16, "heleq.big": 13, "heleq.ask": 26, "heleq.chip": 30,
    "helepov.name": 12, "helepov.chip": 30, "helepov.stop": 28,
    "helenorm.title": 26, "helenorm.rows": (1, 3), "helenorm.text": 40, "helenorm.src": 40,
    "helesteps.title": 26, "helesteps.steps": (2, 5), "helesteps.text": 26, "helesteps.src": 40,
    "helesame.title": 26, "helesame.items": (1, 3), "helesame.text": 30, "helesame.src": 40,
    "heledrowsy.title": 26, "heledrowsy.pill": 36, "heledrowsy.why": 40, "heledrowsy.src": 40,
    "helesafe.title": 26, "helesafe.items": (1, 3), "helesafe.text": 40, "helesafe.src": 40,
    "heletier.title": 30, "heletier.groups": (1, 2), "heletier.label": 22, "heletier.rows": (1, 3), "heletier.text": 30, "heletier.tip": 40, "heletier.src": 46,
    "helerefs.headline": 30, "helerefs.refs": (1, 4), "helerefs.name": 18, "helerefs.sub": 20, "helerefs.chip": 28,
    "helecard.tag": 20, "helecard.lines": (1, 3), "helecard.line": 52,
    "subq.tag": 16, "subq.big": 12, "subq.ask": 26, "subq.chip": 30,
    "subpov.name": 12, "subpov.chip": 30, "subpov.stop": 28,
    "subwhy.title": 26, "subwhy.rows": (1, 3), "subwhy.text": 32, "subwhy.src": 40,
    "subbawal.title": 26, "subbawal.items": (2, 6), "subbawal.text": 14, "subbawal.src": 40,
    "subrules.title": 26, "subrules.items": (1, 4), "subrules.text": 34, "subrules.src": 40,
    "subbatt.title": 26, "subbatt.clock": 24, "subbatt.devices": (1, 5), "subbatt.text": 10, "subbatt.tape": 32, "subbatt.src": 40,
    "subtier.title": 30, "subtier.groups": (1, 2), "subtier.label": 22, "subtier.rows": (1, 4), "subtier.text": 30, "subtier.tip": 40, "subtier.src": 46,
    "subrefs.headline": 30, "subrefs.refs": (1, 4), "subrefs.name": 18, "subrefs.sub": 20, "subrefs.chip": 28,
    "subcard.tag": 20, "subcard.lines": (1, 3), "subcard.line": 52,
    "blnq.tag": 16, "blnq.big": 12, "blnq.ask": 26, "blnq.chip": 30,
    "blnpov.name": 12, "blnpov.chip": 30, "blnpov.stop": 28,
    "blnvs.title": 26, "blnvs.slots": (2, 2), "blnvs.label": 16, "blnvs.lines": (1, 3), "blnvs.line": 16, "blnvs.tip": 32, "blnvs.src": 40,
    "blnwhy.title": 26, "blnwhy.rows": (1, 3), "blnwhy.text": 32, "blnwhy.src": 40,
    "blnseat.title": 26, "blnseat.items": (1, 4), "blnseat.text": 32, "blnseat.src": 40,
    "blncut.title": 26, "blncut.cut": 32, "blncut.avoid": (1, 4), "blncut.text": 11, "blncut.avoidText": 30, "blncut.src": 40,
    "blnready.title": 26, "blnready.rows": (1, 3), "blnready.text": 34, "blnready.src": 40,
    "blntier.title": 30, "blntier.groups": (1, 2), "blntier.label": 22, "blntier.rows": (1, 4), "blntier.text": 30, "blntier.src": 46,
    "blnrefs.headline": 30, "blnrefs.refs": (1, 4), "blnrefs.name": 18, "blnrefs.sub": 20, "blnrefs.chip": 28,
    "blncard.tag": 20, "blncard.lines": (1, 3), "blncard.line": 52,
    "ngpq.tag": 16, "ngpq.big": 12, "ngpq.ask": 26, "ngpq.chip": 30,
    "ngppov.name": 12, "ngppov.chip": 30, "ngppov.stop": 28,
    "ngpgum.title": 26, "ngpgum.rows": (1, 3), "ngpgum.text": 30, "ngpgum.src": 40,
    "ngpstart.title": 26, "ngpstart.rows": (1, 3), "ngpstart.text": 30, "ngpstart.src": 40,
    "ngpsmear.title": 26, "ngpsmear.ask": 34, "ngpsmear.size": 30, "ngpsmear.age": 26, "ngpsmear.src": 40,
    "ngpday.title": 26, "ngpday.slots": (1, 2), "ngpday.text": 16, "ngpday.tip": 30, "ngpday.src": 40,
    "ngpbote.title": 26, "ngpbote.items": (1, 3), "ngpbote.text": 30, "ngpbote.src": 40,
    "ngptier.title": 30, "ngptier.groups": (1, 2), "ngptier.label": 22, "ngptier.rows": (1, 4), "ngptier.text": 30, "ngptier.src": 46,
    "ngprefs.headline": 30, "ngprefs.refs": (1, 4), "ngprefs.name": 18, "ngprefs.sub": 20, "ngprefs.chip": 28,
    "ngpcard.tag": 20, "ngpcard.lines": (1, 3), "ngpcard.line": 52,
    "duaq.tag": 16, "duaq.big": 10, "duaq.ask": 26, "duaq.chip": 30,
    "duapov.name": 12, "duapov.chip": 32, "duapov.stop": 28,
    "duawhy.title": 26, "duawhy.rows": (1, 3), "duawhy.text": 30, "duawhy.src": 40,
    "duaflat.title": 28, "duaflat.spots": (1, 3), "duaflat.text": 18, "duaflat.note": 30, "duaflat.src": 40,
    "duanot.title": 26, "duanot.items": (1, 4), "duanot.text": 16, "duanot.note": 30, "duanot.src": 40,
    "duamove.title": 26, "duamove.rows": (1, 4), "duamove.text": 34, "duamove.src": 40,
    "duatier.title": 30, "duatier.groups": (1, 2), "duatier.label": 22, "duatier.rows": (1, 4), "duatier.text": 30, "duatier.src": 46,
    "duarefs.headline": 30, "duarefs.refs": (1, 4), "duarefs.name": 18, "duarefs.sub": 20, "duarefs.chip": 28,
    "duacard.tag": 20, "duacard.lines": (1, 3), "duacard.line": 52,
    "hlgq.tag": 16, "hlgq.big": 10, "hlgq.ask": 26, "hlgq.chip": 30,
    "hlgpov.name": 12, "hlgpov.chip": 32, "hlgpov.stop": 28,
    "hlgwhy.title": 26, "hlgwhy.rows": (1, 4), "hlgwhy.text": 28, "hlgwhy.src": 40,
    "hlgnever.title": 28, "hlgnever.spots": (1, 3), "hlgnever.text": 16, "hlgnever.note": 30, "hlgnever.src": 40,
    "hlgdo.title": 26, "hlgdo.rows": (1, 4), "hlgdo.text": 30, "hlgdo.src": 40,
    "hlgafter.title": 26, "hlgafter.rows": (1, 3), "hlgafter.text": 34, "hlgafter.src": 40,
    "hlgtier.title": 30, "hlgtier.groups": (1, 2), "hlgtier.label": 22, "hlgtier.rows": (1, 5), "hlgtier.text": 30, "hlgtier.src": 46,
    "hlgrefs.headline": 30, "hlgrefs.refs": (1, 4), "hlgrefs.name": 18, "hlgrefs.sub": 20, "hlgrefs.chip": 28,
    "hlgcard.tag": 20, "hlgcard.lines": (1, 3), "hlgcard.line": 52,
    "kstq.tag": 16, "kstq.big": 9, "kstq.ask": 26, "kstq.chip": 30,
    "kstpov.name": 12, "kstpov.chip": 30, "kstpov.stop": 28,
    "kstarms.title": 26, "kstarms.no": 18, "kstarms.yes": 18, "kstarms.stat": 8, "kstarms.statNote": 28, "kstarms.src": 40,
    "kstrear.title": 26, "kstrear.rows": (1, 4), "kstrear.text": 32, "kstrear.src": 40,
    "kstfit.title": 28, "kstfit.rows": (1, 4), "kstfit.text": 26, "kstfit.src": 40,
    "kstride.title": 26, "kstride.rows": (1, 5), "kstride.text": 30, "kstride.src": 40,
    "ksttier.title": 30, "ksttier.groups": (1, 3), "ksttier.label": 22, "ksttier.rows": (1, 3), "ksttier.text": 34, "ksttier.src": 46,
    "kstrefs.headline": 30, "kstrefs.refs": (1, 4), "kstrefs.name": 18, "kstrefs.sub": 20, "kstrefs.chip": 28,
    "kstcard.tag": 20, "kstcard.lines": (1, 3), "kstcard.line": 52,
    "dprq.tag": 16, "dprq.big": 8, "dprq.ask": 26, "dprq.chip": 30,
    "dprpov.name": 12, "dprpov.chip": 30, "dprpov.stop": 28,
    "dprwhy.title": 26, "dprwhy.rows": (1, 4), "dprwhy.text": 32, "dprwhy.src": 40,
    "dprsteps.title": 26, "dprsteps.rows": (1, 5), "dprsteps.text": 32, "dprsteps.src": 40,
    "dprskip.title": 26, "dprskip.rows": (1, 4), "dprskip.text": 24, "dprskip.note": 30, "dprskip.src": 40,
    "dprtier.title": 30, "dprtier.groups": (1, 3), "dprtier.label": 22, "dprtier.rows": (1, 3), "dprtier.text": 34, "dprtier.src": 46,
    "dprrefs.headline": 30, "dprrefs.refs": (1, 4), "dprrefs.name": 18, "dprrefs.sub": 20, "dprrefs.chip": 28,
    "dprcard.tag": 20, "dprcard.lines": (1, 3), "dprcard.line": 52,
    "balq.tag": 16, "balq.ask": 26, "balq.chip": 30,
    "balpov.name": 12, "balpov.chip": 28, "balpov.stop": 28,
    "balname.title": 26, "balname.name": 18, "balname.alias": 24, "balname.stat": 24, "balname.lines": (1, 3), "balname.line": 32, "balname.src": 40,
    "balvs.title": 26, "balvs.label": 10, "balvs.rows": (1, 3), "balvs.text": 24, "balvs.src": 40,
    "balyear.title": 26, "balyear.stops": (3, 3), "balyear.label": 12, "balyear.rows": (1, 3), "balyear.text": 34, "balyear.src": 40,
    "balother.title": 26, "balother.name": 18, "balother.stat": 24, "balother.rows": (1, 3), "balother.text": 26, "balother.src": 40,
    "baltier.title": 30, "baltier.groups": (1, 3), "baltier.label": 22, "baltier.rows": (1, 3), "baltier.text": 30, "baltier.src": 46,
    "balrefs.headline": 30, "balrefs.refs": (1, 4), "balrefs.name": 18, "balrefs.sub": 20, "balrefs.chip": 28,
    "balcard.tag": 20, "balcard.lines": (1, 3), "balcard.line": 52,
    "cluq.tag": 16, "cluq.ask": 26, "cluq.chip": 30,
    "clupov.name": 12, "clupov.chip": 28, "clupov.stop": 28,
    "cluwhat.title": 28, "cluwhat.label": 12, "cluwhat.lines": (1, 3), "cluwhat.line": 32, "cluwhat.src": 40,
    "clumilk.title": 26, "clumilk.rows": (1, 4), "clumilk.text": 30, "clumilk.src": 40,
    "clusign.title": 26, "clusign.items": (2, 4), "clusign.item": 34, "clusign.note": 20, "clusign.src": 40,
    "cluhelp.title": 24, "cluhelp.rows": (1, 4), "cluhelp.text": 32, "cluhelp.src": 40,
    "clutier.title": 30, "clutier.groups": (1, 3), "clutier.label": 22, "clutier.rows": (1, 3), "clutier.text": 30, "clutier.src": 46,
    "clurefs.headline": 30, "clurefs.refs": (1, 4), "clurefs.name": 18, "clurefs.sub": 20, "clurefs.chip": 28,
    "clucard.tag": 20, "clucard.lines": (1, 3), "clucard.line": 52,
    "ngitiq.tag": 16, "ngitiq.ask": 26, "ngitiq.chip": 30,
    "ngitipov.name": 12, "ngitipov.chip": 28, "ngitipov.stop": 28,
    "ngititwo.title": 26, "ngititwo.label": 12, "ngititwo.lines": (1, 3), "ngititwo.line": 20, "ngititwo.src": 40,
    "ngitiplay.title": 28, "ngitiplay.rows": (1, 4), "ngitiplay.text": 32, "ngitiplay.src": 40,
    "ngiticheck.title": 26, "ngiticheck.items": (2, 5), "ngiticheck.item": 28, "ngiticheck.src": 40,
    "ngitikorek.title": 28, "ngitikorek.value": 10, "ngitikorek.sub": 16, "ngitikorek.note": 34, "ngitikorek.src": 40,
    "ngititier.title": 30, "ngititier.groups": (1, 3), "ngititier.label": 22, "ngititier.rows": (1, 4), "ngititier.text": 32, "ngititier.stamp": 26, "ngititier.src": 46,
    "ngitirefs.headline": 30, "ngitirefs.refs": (1, 4), "ngitirefs.name": 18, "ngitirefs.sub": 20, "ngitirefs.chip": 28,
    "ngiticard.tag": 20, "ngiticard.lines": (1, 3), "ngiticard.line": 52,
    "iriq.tag": 16, "iriq.ask": 26, "iriq.chip": 30,
    "iripov.name": 12, "iripov.chip": 28, "iripov.stop": 28,
    "iriwhy.title": 26, "iriwhy.rows": (1, 3), "iriwhy.text": 34, "iriwhy.src": 40,
    "iritest.title": 28, "iritest.label": 14, "iritest.lines": (1, 3), "iritest.line": 22, "iritest.src": 40,
    "iriweek.title": 26, "iriweek.rows": (2, 3), "iriweek.label": 12, "iriweek.text": 30, "iriweek.note": 36, "iriweek.src": 40,
    "irihelp.title": 26, "irihelp.rows": (1, 4), "irihelp.text": 32, "irihelp.src": 40,
    "iritier.title": 30, "iritier.groups": (1, 3), "iritier.label": 22, "iritier.rows": (1, 3), "iritier.text": 32, "iritier.src": 46,
    "irirefs.headline": 30, "irirefs.refs": (1, 4), "irirefs.name": 18, "irirefs.sub": 20, "irirefs.chip": 28,
    "iricard.tag": 20, "iricard.lines": (1, 3), "iricard.line": 52,
    "puyatq.tag": 12, "puyatq.ask": 26, "puyatq.chip": 30,
    "puyatpov.name": 12, "puyatpov.chip": 28, "puyatpov.stop": 28,
    "puyatwomb.title": 26, "puyatwomb.rows": (1, 3), "puyatwomb.text": 36, "puyatwomb.src": 40,
    "puyatsun.title": 26, "puyatsun.rows": (1, 4), "puyatsun.text": 32, "puyatsun.src": 40,
    "puyatmoon.title": 26, "puyatmoon.rows": (1, 4), "puyatmoon.text": 32, "puyatmoon.src": 40,
    "puyatnap.title": 26, "puyatnap.text": 30, "puyatnap.strip": 40, "puyatnap.src": 40,
    "puyatweeks.title": 26, "puyatweeks.marks": (2, 3), "puyatweeks.label": 10, "puyatweeks.text": 22, "puyatweeks.note": 34, "puyatweeks.src": 40,
    "puyattier.title": 30, "puyattier.groups": (1, 3), "puyattier.label": 22, "puyattier.rows": (1, 3), "puyattier.text": 32, "puyattier.note": 42, "puyattier.src": 46,
    "puyatrefs.headline": 30, "puyatrefs.refs": (1, 4), "puyatrefs.name": 18, "puyatrefs.sub": 20, "puyatrefs.chip": 28,
    "puyatcard.tag": 20, "puyatcard.lines": (1, 3), "puyatcard.line": 52,
    "layoq.tag": 12, "layoq.ask": 26, "layoq.chip": 30,
    "layopov.name": 12, "layopov.chip": 28, "layopov.stop": 28,
    "layoage.title": 26, "layoage.marks": (2, 4), "layoage.label": 8, "layoage.text": 20, "layoage.src": 40,
    "layowhy.title": 26, "layowhy.rows": (1, 3), "layowhy.text": 36, "layowhy.src": 40,
    "layopeek.title": 26, "layopeek.rows": (1, 3), "layopeek.text": 34, "layopeek.src": 40,
    "layobye.title": 26, "layobye.steps": (1, 3), "layobye.text": 32, "layobye.tip": 38, "layobye.src": 40,
    "layotier.title": 30, "layotier.groups": (1, 3), "layotier.label": 22, "layotier.rows": (1, 4), "layotier.text": 34, "layotier.note": 42, "layotier.src": 46,
    "layorefs.headline": 30, "layorefs.refs": (1, 4), "layorefs.name": 18, "layorefs.sub": 20, "layorefs.chip": 28,
    "layocard.tag": 20, "layocard.lines": (1, 3), "layocard.line": 52,
    "paligoq.tag": 12, "paligoq.ask": 24, "paligoq.tiles": (3, 3), "paligoq.tile": 4, "paligoq.chip": 30,
    "pawisdad.name": 12, "pawisdad.chip": 28, "pawisdad.stop": 28,
    "tubweek.title": 24, "tubweek.label": 26, "tubweek.note": 32, "tubweek.src": 40,
    "toptail.title": 26, "toptail.spots": (1, 4), "toptail.label": 10, "toptail.note": 30, "toptail.src": 40,
    "elbowdip.title": 26, "elbowdip.rows": (1, 4), "elbowdip.text": 34, "elbowdip.src": 40,
    "handstay.title": 26, "handstay.rows": (1, 3), "handstay.text": 34, "handstay.src": 40,
    "tubtiers.title": 30, "tubtiers.groups": (1, 3), "tubtiers.label": 22, "tubtiers.rows": (1, 2), "tubtiers.text": 34, "tubtiers.src": 46,
    "bubblerefs.headline": 30, "bubblerefs.refs": (1, 4), "bubblerefs.name": 18, "bubblerefs.sub": 20, "bubblerefs.chip": 28,
    "towelcard.tag": 20, "towelcard.lines": (1, 3), "towelcard.line": 52,
    "tsupq.tag": 12, "tsupq.ask": 24, "tsupq.chip": 30,
    "tsupcry.name": 12, "tsupcry.chip": 28, "tsupcry.stop": 28,
    "tsupwhen.title": 24, "tsupwhen.cards": (1, 2), "tsupwhen.text": 40, "tsupwhen.note": 30, "tsupwhen.src": 40,
    "tsupnap.title": 24, "tsupnap.rows": (1, 3), "tsupnap.text": 32, "tsupnap.src": 40,
    "tsupfeed.title": 24, "tsupfeed.rows": (1, 3), "tsupfeed.text": 32, "tsupfeed.src": 40,
    "honeyx.title": 24, "honeyx.stamp": 8, "honeyx.stat": 30, "honeyx.note": 32, "honeyx.src": 40,
    "tsupsafe.title": 24, "tsupsafe.rows": (1, 4), "tsupsafe.text": 34, "tsupsafe.src": 40,
    "tsuptiers.title": 30, "tsuptiers.groups": (1, 3), "tsuptiers.label": 22, "tsuptiers.rows": (1, 3), "tsuptiers.text": 34, "tsuptiers.src": 46,
    "tsuprefs.headline": 30, "tsuprefs.refs": (1, 4), "tsuprefs.name": 18, "tsuprefs.sub": 20, "tsuprefs.chip": 28,
    "tsupcard.tag": 20, "tsupcard.lines": (1, 3), "tsupcard.line": 52,
    "tihayaq.tag": 12, "tihayaq.ask": 24, "tihayaq.chip": 30,
    "cribnight.name": 12, "cribnight.chip": 28, "cribnight.stop": 28,
    "posecards.title": 24, "posecards.cards": (2, 3), "posecards.text": 30, "posecards.note": 34, "posecards.src": 40,
    "pipeslide.title": 24, "pipeslide.name": 24, "pipeslide.stat": 30, "pipeslide.note": 30, "pipeslide.src": 40,
    "barecrib.title": 24, "barecrib.rules": (1, 3), "barecrib.text": 34, "barecrib.src": 40,
    "roomnear.title": 24, "roomnear.rows": (1, 3), "roomnear.text": 30, "roomnear.src": 40,
    "rollboth.title": 24, "rollboth.steps": (1, 3), "rollboth.text": 36, "rollboth.src": 40,
    "sleeptiers.title": 30, "sleeptiers.groups": (1, 3), "sleeptiers.label": 22, "sleeptiers.rows": (1, 3), "sleeptiers.text": 36, "sleeptiers.src": 46,
    "moonrefs.headline": 30, "moonrefs.refs": (1, 4), "moonrefs.name": 18, "moonrefs.sub": 20, "moonrefs.chip": 28,
    "tihayacard.tag": 20, "tihayacard.lines": (1, 3), "tihayacard.line": 52,
    "kukoq.tag": 12, "kukoq.ask": 24, "kukoq.chip": 34,
    "kukonap.name": 12, "kukonap.chip": 30, "kukonap.stop": 28,
    "wavehand.title": 24, "wavehand.name": 24, "wavehand.stat": 30, "wavehand.note": 34, "wavehand.src": 40,
    "trimtools.title": 24, "trimtools.tools": (2, 3), "trimtools.text": 30, "trimtools.tag": 14, "trimtools.nope": 28, "trimtools.src": 40,
    "naptrim.title": 24, "naptrim.opts": (1, 3), "naptrim.text": 28, "naptrim.src": 40,
    "tippress.title": 24, "tippress.rules": (1, 3), "tippress.text": 36, "tippress.src": 40,
    "nailcal.title": 24, "nailcal.rows": (1, 2), "nailcal.label": 14, "nailcal.text": 24, "nailcal.note": 52, "nailcal.src": 40,
    "nailtiers.title": 30, "nailtiers.groups": (1, 3), "nailtiers.label": 22, "nailtiers.rows": (1, 3), "nailtiers.text": 40, "nailtiers.src": 46,
    "clipperrefs.headline": 30, "clipperrefs.refs": (1, 4), "clipperrefs.name": 18, "clipperrefs.sub": 20, "clipperrefs.chip": 28,
    "kukocard.tag": 20, "kukocard.lines": (1, 3), "kukocard.line": 52,
    "tearq.tag": 12, "tearq.ask": 26, "tearq.chip": 34,
    "mutamorn.name": 12, "mutamorn.chip": 30, "mutamorn.stop": 28,
    "ductmap.title": 24, "ductmap.name": 24, "ductmap.stat": 28, "ductmap.note": 34, "ductmap.src": 40,
    "cottonsteps.title": 24, "cottonsteps.steps": (2, 3), "cottonsteps.text": 34, "cottonsteps.note": 32, "cottonsteps.src": 40,
    "swabmaybe.title": 24, "swabmaybe.badge": 20, "swabmaybe.rules": (1, 3), "swabmaybe.text": 34, "swabmaybe.src": 40,
    "ductyear.title": 24, "ductyear.big": 5, "ductyear.bigLabel": 20, "ductyear.chip": 28, "ductyear.note": 40, "ductyear.src": 40,
    "eyetiers.title": 30, "eyetiers.groups": (2, 3), "eyetiers.label": 22, "eyetiers.rows": (1, 3), "eyetiers.text": 38, "eyetiers.src": 46,
    "tissuerefs.headline": 30, "tissuerefs.refs": (1, 4), "tissuerefs.name": 18, "tissuerefs.sub": 20, "tissuerefs.chip": 28,
    "eyecard.tag": 20, "eyecard.lines": (1, 3), "eyecard.line": 52,
    "halikq.tag": 22, "halikq.ask": 26,
    "halikwhy.title": 24, "halikwhy.rows": (2, 2), "halikwhy.text": 24, "halikwhy.note": 30,
    "halikcheck.title": 24, "halikcheck.rows": (1, 4), "halikcheck.text": 30, "halikcheck.src": 12, "halikcheck.blank": 20,
    "halikheal.title": 26, "halikheal.steps": (3, 3), "halikheal.step": 10, "halikheal.label": 34, "halikheal.note": 36, "halikheal.src": 40,
    "halikstamp.ask": 26, "halikstamp.label": 60, "halikstamp.src": 40,
    "halikdo.title": 26, "halikdo.rows": (1, 3), "halikdo.text": 32, "halikdo.src": 40,
    "haliktier.title": 30, "haliktier.groups": (1, 3), "haliktier.label": 24, "haliktier.rows": (1, 3), "haliktier.text": 34, "haliktier.src": 40,
    "halikrefs.headline": 30, "halikrefs.refs": (1, 4), "halikrefs.name": 18, "halikrefs.sub": 22, "halikrefs.chip": 28,
    "halikcard.tag": 20, "halikcard.lines": (1, 3), "halikcard.line": 52,
    "wikaq.tag": 22, "wikaq.ask": 24,
    "wikawhy.title": 24, "wikawhy.rows": (2, 2), "wikawhy.text": 24, "wikawhy.note": 30,
    "wikacheck.title": 24, "wikacheck.rows": (1, 4), "wikacheck.text": 30, "wikacheck.src": 12, "wikacheck.blank": 20,
    "wikawords.title": 26, "wikawords.lang": 10, "wikawords.label": 34, "wikawords.note": 36, "wikawords.src": 40,
    "wikastamp.ask": 26, "wikastamp.label": 60, "wikastamp.src": 40,
    "wikatalk.title": 26, "wikatalk.rows": (1, 3), "wikatalk.text": 32, "wikatalk.src": 40,
    "wikatier.title": 30, "wikatier.groups": (1, 3), "wikatier.label": 24, "wikatier.rows": (1, 3), "wikatier.text": 34, "wikatier.src": 40,
    "wikarefs.headline": 30, "wikarefs.refs": (1, 4), "wikarefs.name": 18, "wikarefs.sub": 22, "wikarefs.chip": 28,
    "wikacard.tag": 20, "wikacard.lines": (1, 3), "wikacard.line": 52,
    "bigkisq.tag": 22, "bigkisq.ask": 26,
    "pusodwhy.title": 24, "pusodwhy.rows": (2, 2), "pusodwhy.text": 22, "pusodwhy.note": 32,
    "holecheck.title": 24, "holecheck.rows": (1, 4), "holecheck.text": 30, "holecheck.src": 12, "holecheck.blank": 20,
    "closeyears.title": 24, "closeyears.label": 30, "closeyears.note": 34, "closeyears.src": 40,
    "bandstamp.ask": 26, "bandstamp.label": 60, "bandstamp.src": 40,
    "letbe.title": 26, "letbe.rows": (1, 3), "letbe.text": 32, "letbe.src": 40,
    "bulgetier.title": 30, "bulgetier.groups": (2, 3), "bulgetier.label": 22, "bulgetier.rows": (1, 3), "bulgetier.text": 34, "bulgetier.src": 40,
    "sashrefs.headline": 30, "sashrefs.refs": (1, 4), "sashrefs.name": 18, "sashrefs.sub": 20, "sashrefs.chip": 28,
    "pusodcard.tag": 20, "pusodcard.lines": (1, 3), "pusodcard.line": 52,
    "laptopawake.sticky": 10, "laptopawake.screen": 14, "laptopawake.phone": 16, "laptopawake.rules": (1, 3), "laptopawake.rule": 30, "laptopawake.plan": 26,
    "packmyth.ask": 24, "packmyth.pack": 8, "packmyth.tag": 10, "packmyth.stamp": 14, "packmyth.chip": 26,
    "cartnight.badge": 22, "cartnight.items": (2, 4), "cartnight.name": 16, "cartnight.pcs": 8, "cartnight.price": 8, "cartnight.chip": 24,
    "shotpick.file": 14, "shotpick.prompt": (1, 5), "shotpick.line": 32, "shotpick.chip": 22,
    "unitrank.title": 24, "unitrank.rows": (2, 4), "unitrank.name": 14, "unitrank.math": 16, "unitrank.per": 8, "unitrank.tag": 20,
    "unitrank.best": 22, "unitrank.note": 30,
    "nightfeed.pov": 26, "nightfeed.time": 8, "nightfeed.phone": 14, "nightfeed.chip": 26,
    "watchloop.title": 22, "watchloop.prompt": (1, 7), "watchloop.line": 32, "watchloop.apps": (2, 3), "watchloop.app": 12,
    "watchloop.every": 20, "watchloop.off": 14,
    "firstping.sky": 20, "firstping.from": 14, "firstping.banner": 28, "firstping.title": 18, "firstping.items": (2, 4), "firstping.item": 28,
    "okfirst.tag": 26, "okfirst.to": 18, "okfirst.subject": 26, "okfirst.lines": (1, 3), "okfirst.line": 30, "okfirst.word": 12,
    "okfirst.ask": 20, "okfirst.stamp": 10, "okfirst.plan": 24, "okfirst.meter": 22,
    "lidshut.claim": 42, "lidshut.lines": (1, 4), "lidshut.line": 22, "lidshut.stamp": 18, "lidshut.chip": 26,
    "repopick.title": 22, "repopick.repos": (2, 4), "repopick.repo": 22, "repopick.branch": 12, "repopick.prompt": (1, 4),
    "repopick.line": 30, "repopick.mode": 16, "repopick.sent": 24, "repopick.chip": 26,
    "strollerwalk.sky": 22, "strollerwalk.steps": (2, 4), "strollerwalk.step": 22, "strollerwalk.home": 18, "strollerwalk.chip": 26,
    "branchcard.title": 22, "branchcard.branch": 26, "branchcard.diff": (1, 4), "branchcard.line": 28, "branchcard.button": 12,
    "branchcard.done": 16, "branchcard.chips": (1, 3), "branchcard.chip": 30,
    "hook.output": 28, "props": (1, 4), "prop.label": 12, "source.name": 30, "source.detail": 44,
}


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


class Check:
    """Collects the errors of one scene; every message names the scene and the path to the bad field."""

    def __init__(self, scene):
        self.errors = []
        self.name = f"scene {scene.get('id', '?')} ({scene.get('type', '?')})"
        self.captions = len(scene.get("captions") or [])

    def error(self, path, message):
        self.errors.append(f"{self.name}: {path} {message}")

    def text(self, node, key, path, limit, required=True):
        value = node.get(key) if isinstance(node, dict) else None
        if value is None and not required:
            return
        if not is_text(value):
            return self.error(f"{path}{key}", "must be non-empty text")
        if len(value) > limit:
            self.error(f"{path}{key}", f"is {len(value)} characters, the limit is {limit} (it would overflow the frame)")

    def beat(self, path, value):
        if is_number(value):
            if value < 0:
                self.error(path, f"is {value}: a beat cannot be before the scene starts")
            return
        m = BEAT.fullmatch(value) if isinstance(value, str) else None
        if not m:
            return self.error(path, f"'{value}' is not a beat: use seconds like 1.5, or a caption anchor like 'c2' or 'c2+0.35'")
        if int(m[1]) >= self.captions:
            self.error(path, f"'{value}' points at caption {m[1]} but the scene has {self.captions} (c0..c{self.captions - 1})")

    def has_beat(self, node, key, path):
        """Presence only: the value itself is checked for every 'at' key by check_every_beat."""
        if key not in node:
            self.error(f"{path}{key}", "is missing")

    def entries(self, node, key, path, limits):
        items = node.get(key)
        low, high = limits
        if not isinstance(items, list) or not low <= len(items) <= high:
            self.error(f"{path}{key}", f"must be a list of {low} to {high} entries")
            return []
        return items


def check_every_beat(node, check, path=""):
    """Whatever the type, any 'at' / '...At' key must hold a valid beat."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "at" or key.endswith("At"):
                check.beat(f"{path}{key}", value)
            else:
                check_every_beat(value, check, f"{path}{key}.")
    elif isinstance(node, list):
        for i, value in enumerate(node):
            check_every_beat(value, check, f"{path[:-1]}[{i}].")


def check_list(scene, c):
    for i, item in enumerate(c.entries(scene, "items", "", LIMITS["list.items"])):
        where = f"items[{i}]."
        if not isinstance(item, dict):
            c.error(f"items[{i}]", "must be an object like {\"text\": \"...\", \"at\": \"c0\"}")
            continue
        c.text(item, "text", where, LIMITS["list.text"])
        c.text(item, "sub", where, LIMITS["list.sub"], required=False)
        c.has_beat(item, "at", where)


def check_quote(scene, c):
    c.text(scene, "quote", "", LIMITS["quote.quote"])
    c.text(scene, "by", "", LIMITS["quote.by"])
    c.text(scene, "label", "", LIMITS["quote.label"], required=False)


def check_compare(scene, c):
    for side in ("left", "right"):
        node = scene[side]
        if not isinstance(node, dict):
            c.error(side, "must be an object like {\"title\": \"...\", \"items\": [\"...\"], \"at\": \"c1\"}")
            continue
        c.text(node, "title", f"{side}.", LIMITS["compare.title"])
        c.has_beat(node, "at", f"{side}.")
        for i, item in enumerate(c.entries(node, "items", f"{side}.", LIMITS["compare.items"])):
            if not is_text(item):
                c.error(f"{side}.items[{i}]", "must be non-empty text")
            elif len(item) > LIMITS["compare.text"]:
                c.error(f"{side}.items[{i}]", f"is {len(item)} characters, the limit is {LIMITS['compare.text']}")


def check_stat(scene, c):
    value = scene["value"]
    if not (is_number(value) and value >= 0 or is_text(value)):
        c.error("value", "must be a number (counts up from 0) or short text such as \"2:58\"")
    elif len(str(value)) > LIMITS["stat.value"]:
        c.error("value", f"is {len(str(value))} characters, the limit is {LIMITS['stat.value']}")
    c.text(scene, "label", "", LIMITS["stat.label"])
    for key in ("prefix", "suffix"):
        c.text(scene, key, "", LIMITS["stat.affix"], required=False)


def check_app(scene, c):
    if isinstance(scene["taps"], list) and len(scene["taps"]) > LIMITS["app.taps"]:
        c.error("taps", f"has {len(scene['taps'])} taps, the limit is {LIMITS['app.taps']} (a third log row sits under the speech bubble)")


def check_cta(scene, c):
    visible = re.sub(r"[*_]", "", scene["headline"]) if isinstance(scene["headline"], str) else ""
    if len(visible) > LIMITS["cta.headline"]:
        c.error("headline", f"is {len(visible)} characters, the limit is {LIMITS['cta.headline']} (it wraps into the handle)")


def check_code(scene, c):
    lines = c.entries(scene, "lines", "", LIMITS["code.lines"])
    for i, line in enumerate(lines):
        if not isinstance(line, str):
            c.error(f"lines[{i}]", "must be text (an empty string is a blank line)")
        elif len(line) > LIMITS["code.line"]:
            c.error(f"lines[{i}]", f"is {len(line)} characters, the limit is {LIMITS['code.line']} (it would run off the editor)")
    c.text(scene, "file", "", LIMITS["code.file"], required=False)
    if "highlights" in scene:
        for i, h in enumerate(c.entries(scene, "highlights", "", LIMITS["code.highlights"])):
            if not isinstance(h, dict) or not isinstance(h.get("line"), int) or not 0 <= h["line"] < len(lines):
                c.error(f"highlights[{i}]", f"must be like {{\"line\": 0, \"at\": \"c2\"}} with line 0..{max(len(lines) - 1, 0)}")
            else:
                c.has_beat(h, "at", f"highlights[{i}].")


def check_steps(scene, c):
    for i, step in enumerate(c.entries(scene, "steps", "", LIMITS["steps.steps"])):
        where = f"steps[{i}]."
        if not isinstance(step, dict):
            c.error(f"steps[{i}]", "must be an object like {\"text\": \"...\", \"at\": \"c0\"}")
            continue
        c.text(step, "text", where, LIMITS["steps.text"])
        c.text(step, "sub", where, LIMITS["steps.sub"], required=False)
        c.has_beat(step, "at", where)


def check_chart(scene, c):
    bars = c.entries(scene, "bars", "", LIMITS["chart.bars"])
    for i, bar in enumerate(bars):
        where = f"bars[{i}]."
        if not isinstance(bar, dict):
            c.error(f"bars[{i}]", "must be an object like {\"label\": \"Mon\", \"value\": 4, \"at\": \"c1\"}")
            continue
        c.text(bar, "label", where, LIMITS["chart.label"])
        if not (is_number(bar.get("value")) and bar["value"] >= 0):
            c.error(f"{where}value", "must be a number, 0 or more")
        c.has_beat(bar, "at", where)
    if bars and all(isinstance(b, dict) and is_number(b.get("value")) for b in bars) and max(b["value"] for b in bars) <= 0:
        c.error("bars", "need at least one value above 0")
    for key in ("prefix", "suffix"):
        c.text(scene, key, "", LIMITS["chart.affix"], required=False)
    if "highlight" in scene and not (isinstance(scene["highlight"], int) and 0 <= scene["highlight"] < len(bars)):
        c.error("highlight", f"must be a bar index 0..{max(len(bars) - 1, 0)}")


def check_chat(scene, c):
    """An AI chat window: the prompt types itself line by line, a Send button pops, then the reply lines come in."""
    for i, line in enumerate(c.entries(scene, "prompt", "", LIMITS["chat.prompt"])):
        if not isinstance(line, str):
            c.error(f"prompt[{i}]", "must be text (an empty string is a blank line)")
        elif len(line) > LIMITS["chat.line"]:
            c.error(f"prompt[{i}]", f"is {len(line)} characters, the limit is {LIMITS['chat.line']} (it would run off the window)")
    c.text(scene, "app", "", LIMITS["chat.app"], required=False)
    if "reply" in scene:
        for i, line in enumerate(c.entries(scene, "reply", "", LIMITS["chat.reply"])):
            if not is_text(line):
                c.error(f"reply[{i}]", "must be non-empty text")
            elif len(line) > LIMITS["chat.replyLine"]:
                c.error(f"reply[{i}]", f"is {len(line)} characters, the limit is {LIMITS['chat.replyLine']}")
        c.has_beat(scene, "replyAt", "")
    elif "replyAt" in scene:
        c.error("replyAt", "is set but there is no reply")


def _texts(c, scene, key, limits, line_limit, blank=False):
    for i, line in enumerate(c.entries(scene, key, "", limits)):
        visible = re.sub(r"[*_]", "", line) if isinstance(line, str) else None
        if visible is None or not (blank or visible.strip()):
            c.error(f"{key}[{i}]", "must be non-empty text")
        elif len(visible) > line_limit:
            c.error(f"{key}[{i}]", f"is {len(visible)} characters, the limit is {line_limit}")


def check_title(scene, c):
    """Big opening title: 1 to 5 short lines that rise in one after another, under a small tag."""
    _texts(c, scene, "lines", LIMITS["title.lines"], LIMITS["title.line"])
    c.text(scene, "tag", "", LIMITS["title.tag"], required=False)


CLOCK = re.compile(r"(\d{1,2}):(\d{2}) ?([AaPp][Mm])?")


def check_counter(scene, c):
    """A card whose number counts up, with an optional running clock, a shout below it and a meter that drains."""
    c.text(scene, "label", "", LIMITS["counter.label"])
    if not (is_number(scene["value"]) and scene["value"] >= 0 and len(str(scene["value"])) <= 6):
        c.error("value", "must be a number, 0 or more, up to 6 characters")
    c.text(scene, "bubble", "", LIMITS["counter.bubble"], required=False)
    c.text(scene, "meter", "", LIMITS["counter.meter"], required=False)
    if "clock" in scene:
        clock = scene["clock"]
        if not (isinstance(clock, dict) and isinstance(clock.get("from"), str) and CLOCK.fullmatch(clock["from"])
                and is_number(clock.get("minutes")) and 0 < clock["minutes"] <= 600):
            c.error("clock", "must be like {\"from\": \"8:47 PM\", \"minutes\": 45}")


STORY_ART = ("dino", "note")
PAYOFF_ART = ("moon", "coffee")


def check_storybook(scene, c):
    """A storybook page: chapter tag, title, an optional doodle that draws itself, and lines that come in one by one."""
    c.text(scene, "chapter", "", LIMITS["storybook.chapter"], required=False)
    _texts(c, scene, "title", LIMITS["storybook.title"], LIMITS["storybook.titleLine"])
    _texts(c, scene, "lines", LIMITS["storybook.lines"], LIMITS["storybook.line"])
    if "art" in scene and scene["art"] not in STORY_ART:
        c.error("art", f"must be one of {list(STORY_ART)}")


def check_payoff(scene, c):
    """The result: a small label, one huge number that counts up with its unit, and a note."""
    c.text(scene, "label", "", LIMITS["payoff.label"])
    if not (is_number(scene["value"]) and scene["value"] >= 0 and len(str(scene["value"])) <= 4):
        c.error("value", "must be a number, 0 or more, up to 4 characters")
    c.text(scene, "unit", "", LIMITS["payoff.unit"], required=False)
    c.text(scene, "note", "", LIMITS["payoff.note"], required=False)
    if "art" in scene and scene["art"] not in PAYOFF_ART:
        c.error("art", f"must be one of {list(PAYOFF_ART)}")


def check_outro(scene, c):
    """Ending: one or two call-to-action cards, then the logo sketches itself in over the handle."""
    for i, card in enumerate(c.entries(scene, "cards", "", LIMITS["outro.cards"])):
        where = f"cards[{i}]."
        if not isinstance(card, dict):
            c.error(f"cards[{i}]", "must be an object like {\"tag\": \"SAVE THIS\", \"text\": \"...\"}")
            continue
        c.text(card, "tag", where, LIMITS["outro.tag"])
        c.text(card, "text", where, LIMITS["outro.text"])
    c.text(scene, "handle", "", LIMITS["outro.handle"], required=False)


# ---------- AI Dad Hack #1 set (ep101): lockscreen, nightlog, toolrun, stickies, call ----------
HOUR = re.compile(r"(\d{1,2}) ?([AaPp][Mm])")
MARK_TIME = re.compile(r"(\d{1,2}):(\d{2})")


def check_lockscreen(scene, c):
    """A phone lock screen: the time, a date line, then notifications that drop in one by one ("alert" ones in coral)."""
    c.text(scene, "time", "", LIMITS["lockscreen.time"])
    c.text(scene, "date", "", LIMITS["lockscreen.date"], required=False)
    for i, note in enumerate(c.entries(scene, "notes", "", LIMITS["lockscreen.notes"])):
        if not isinstance(note, dict):
            c.error(f"notes[{i}]", "must be an object like {\"app\": \"CALENDAR\", \"text\": \"Standup in 5 min\"}")
            continue
        c.text(note, "app", f"notes[{i}].", LIMITS["lockscreen.app"])
        c.text(note, "text", f"notes[{i}].", LIMITS["lockscreen.text"])


def check_nightlog(scene, c):
    """A night sky card: a timeline from "from" to "to" (moon to sun), bottles that drop at each mark, a count, a stamp."""
    c.text(scene, "label", "", LIMITS["nightlog.label"])
    for key in ("from", "to"):
        c.text(scene, key, "", LIMITS["nightlog.end"])
        if isinstance(scene.get(key), str) and not HOUR.fullmatch(scene[key]):
            c.error(key, "must be an hour like \"12 AM\" or \"6 AM\"")
    for i, mark in enumerate(c.entries(scene, "marks", "", LIMITS["nightlog.marks"])):
        if not (isinstance(mark, dict) and isinstance(mark.get("time"), str) and MARK_TIME.fullmatch(mark["time"])):
            c.error(f"marks[{i}]", "must be like {\"time\": \"2:10\", \"at\": \"c1\"}")
    c.text(scene, "stamp", "", LIMITS["nightlog.stamp"], required=False)


def check_toolrun(scene, c):
    """An agent at work: the ask types into a bubble, then tool cards run (dots, then a check) and a done line lands."""
    c.text(scene, "app", "", LIMITS["toolrun.app"], required=False)
    _texts(c, scene, "ask", LIMITS["toolrun.ask"], LIMITS["toolrun.askLine"])
    for i, tool in enumerate(c.entries(scene, "tools", "", LIMITS["toolrun.tools"])):
        if not isinstance(tool, dict):
            c.error(f"tools[{i}]", "must be an object like {\"tool\": \"JIRA\", \"text\": \"3 tickets\", \"chips\": [...]}")
            continue
        c.text(tool, "tool", f"tools[{i}].", LIMITS["toolrun.tool"])
        c.text(tool, "text", f"tools[{i}].", LIMITS["toolrun.text"])
        if "chips" in tool:
            for k, chip in enumerate(c.entries(tool, "chips", f"tools[{i}].", LIMITS["toolrun.chips"])):
                if not is_text(chip) or len(chip) > LIMITS["toolrun.chip"]:
                    c.error(f"tools[{i}].chips[{k}]", f"must be text up to {LIMITS['toolrun.chip']} characters")
    c.text(scene, "done", "", LIMITS["toolrun.done"], required=False)


def check_stickies(scene, c):
    """Sticky notes slapped onto the page one by one (amber, mint, peach), with an optional rubber stamp at the end."""
    c.text(scene, "title", "", LIMITS["stickies.title"], required=False)
    for i, note in enumerate(c.entries(scene, "notes", "", LIMITS["stickies.notes"])):
        if not isinstance(note, dict):
            c.error(f"notes[{i}]", "must be an object like {\"head\": \"YESTERDAY\", \"text\": \"...\"}")
            continue
        c.text(note, "head", f"notes[{i}].", LIMITS["stickies.head"])
        c.text(note, "text", f"notes[{i}].", LIMITS["stickies.text"])
    c.text(scene, "stamp", "", LIMITS["stickies.stamp"], required=False)


def check_call(scene, c):
    """A video call: REC timer counting up to "seconds", teammate tiles plus a tired-dad tile, reactions, a note."""
    c.text(scene, "label", "", LIMITS["call.label"])
    if not (is_number(scene["seconds"]) and 1 <= scene["seconds"] <= 3599):
        c.error("seconds", "must be a number of seconds from 1 to 3599")
    for i, person in enumerate(c.entries(scene, "people", "", LIMITS["call.people"])):
        if not is_text(person) or len(person) > LIMITS["call.person"]:
            c.error(f"people[{i}]", f"must be initials or a short name, up to {LIMITS['call.person']} characters")
    c.text(scene, "note", "", LIMITS["call.note"], required=False)


def check_voicenote(scene, c):
    """Dictation in a chat app: the mic pulses, a waveform and a timer run, the spoken words appear, Send, a reply."""
    c.text(scene, "app", "", LIMITS["voicenote.app"], required=False)
    _texts(c, scene, "lines", LIMITS["voicenote.lines"], LIMITS["voicenote.line"])
    if not (is_number(scene["seconds"]) and 1 <= scene["seconds"] <= 599):
        c.error("seconds", "must be the recording length in seconds, 1 to 599")
    c.text(scene, "reply", "", LIMITS["voicenote.reply"], required=False)


# ---------- AI Dad Hack #1 v3 set (ep101, meals): fridge, battery, photochat, mealboard, receipt ----------
def _icon_items(c, scene, key, limits, name_key, name_limit, icon_limit, extra=()):
    for i, item in enumerate(c.entries(scene, key, "", limits)):
        if not isinstance(item, dict):
            c.error(f"{key}[{i}]", f"must be an object like {{\"icon\": \"🥚\", \"{name_key}\": \"...\"}}")
            continue
        c.text(item, name_key, f"{key}[{i}].", name_limit)
        c.text(item, "icon", f"{key}[{i}].", icon_limit, required=False)
        for k, lim in extra:
            c.text(item, k, f"{key}[{i}].", lim, required=False)


def check_fridge(scene, c):
    """A doodle fridge whose door swings open on a few lonely items, then a speech bubble."""
    c.text(scene, "tag", "", LIMITS["fridge.tag"], required=False)
    _icon_items(c, scene, "items", LIMITS["fridge.items"], "name", LIMITS["fridge.name"], LIMITS["fridge.icon"])
    c.text(scene, "bubble", "", LIMITS["fridge.bubble"], required=False)


def check_battery(scene, c):
    """One or two tired-parent cards whose batteries drain, then a big line underneath."""
    for i, p in enumerate(c.entries(scene, "people", "", LIMITS["battery.people"])):
        if not isinstance(p, dict):
            c.error(f"people[{i}]", "must be an object like {\"name\": \"DAD\", \"look\": \"man\", \"sleep\": \"3h sleep\", \"level\": 8}")
            continue
        c.text(p, "name", f"people[{i}].", LIMITS["battery.name"])
        c.text(p, "sleep", f"people[{i}].", LIMITS["battery.sleep"], required=False)
        if "level" in p and not (is_number(p["level"]) and 0 <= p["level"] <= 100):
            c.error(f"people[{i}].level", "must be a battery percentage from 0 to 100")
        # required, no default: ep101 drew mom as a man while "look" defaulted to "man"
        if p.get("look") not in ("man", "woman"):
            c.error(f"people[{i}].look", 'is required: "man" or "woman", so each person is drawn as who they are')
    c.text(scene, "line", "", LIMITS["battery.line"], required=False)


def check_photochat(scene, c):
    """A chat window: a photo drops in, extra items arrive as voice chips, the prompt types, the send arrow pops."""
    c.text(scene, "app", "", LIMITS["photochat.app"], required=False)
    c.text(scene, "photo", "", LIMITS["photochat.photo"])
    if "extras" in scene:
        for i, x in enumerate(c.entries(scene, "extras", "", LIMITS["photochat.extras"])):
            if not is_text(x) or len(x) > LIMITS["photochat.extra"]:
                c.error(f"extras[{i}]", f"must be text up to {LIMITS['photochat.extra']} characters")
    _texts(c, scene, "prompt", LIMITS["photochat.prompt"], LIMITS["photochat.line"])


def check_mealboard(scene, c):
    """Meal cards (breakfast to dinner) flip onto a 2x2 board; an optional ribbon ties two of them together."""
    c.text(scene, "title", "", LIMITS["mealboard.title"], required=False)
    _icon_items(c, scene, "meals", LIMITS["mealboard.meals"], "name", LIMITS["mealboard.name"], LIMITS["mealboard.icon"],
                extra=(("time", LIMITS["mealboard.time"]), ("note", LIMITS["mealboard.note"])))
    c.text(scene, "ribbon", "", LIMITS["mealboard.ribbon"], required=False)


def check_receipt(scene, c):
    """A shopping receipt prints line by line, the total adds up, and an estimate stamp lands."""
    c.text(scene, "title", "", LIMITS["receipt.title"], required=False)
    for i, item in enumerate(c.entries(scene, "items", "", LIMITS["receipt.items"])):
        if not (isinstance(item, dict) and is_text(item.get("name")) and len(item["name"]) <= LIMITS["receipt.name"]
                and is_number(item.get("price")) and item["price"] >= 0):
            c.error(f"items[{i}]", f"must be like {{\"name\": up to {LIMITS['receipt.name']} characters, \"price\": 60}}")
    c.text(scene, "note", "", LIMITS["receipt.note"], required=False)


# ---------- AI Dad Hack #3 (ep103, baby budget): budgetbar ----------
def check_budgetbar(scene, c):
    """A weekly budget bar: the spend counts up, colored parts fill the bar one by one, then what is left pops in."""
    c.text(scene, "label", "", LIMITS["budgetbar.label"], required=False)
    cap = scene.get("cap")
    if not (is_number(cap) and cap > 0):
        c.error("cap", "must be the budget, a number above 0")
    total = 0
    for i, item in enumerate(c.entries(scene, "parts", "", LIMITS["budgetbar.parts"])):
        if not (isinstance(item, dict) and is_text(item.get("name")) and len(item["name"]) <= LIMITS["budgetbar.name"]
                and is_number(item.get("amount")) and item["amount"] >= 0):
            c.error(f"parts[{i}]", f"must be like {{\"name\": up to {LIMITS['budgetbar.name']} characters, \"amount\": 899}}")
            continue
        total += item["amount"]
    if is_number(cap) and cap > 0 and total > cap:
        c.error("parts", f"add up to {total}, more than the cap {cap} (the bar would overflow)")
    c.text(scene, "note", "", LIMITS["budgetbar.note"], required=False)


# ---------- AI Dad Hack #4 (ep104, night-before bag check): povcard, bagspread, snapask, packcheck, nightmorning ----------
def _line_items(c, scene, key, limits, limit):
    """A list of short texts, or {"text", "at"} objects when an item needs its own beat."""
    for i, item in enumerate(c.entries(scene, key, "", limits)):
        text = item.get("text") if isinstance(item, dict) else item
        if not is_text(text) or len(text) > limit:
            c.error(f"{key}[{i}]", f"must be text up to {limit} characters (or {{\"text\": ..., \"at\": \"c1\"}})")


def check_povcard(scene, c):
    """A POV hook: a coral "POV:" slams, the line rises in, a doodle clock ticks on, context chips pop beside it."""
    c.text(scene, "pov", "", LIMITS["povcard.pov"])
    c.text(scene, "time", "", LIMITS["povcard.time"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["povcard.chips"], LIMITS["povcard.chip"])


def check_bagspread(scene, c):
    """Everything from the bag laid out on a bed; item cards drop on, then a camera frame closes in and the shutter flashes."""
    c.text(scene, "tag", "", LIMITS["bagspread.tag"], required=False)
    _icon_items(c, scene, "items", LIMITS["bagspread.items"], "name", LIMITS["bagspread.name"], LIMITS["bagspread.icon"])
    c.text(scene, "shot", "", LIMITS["bagspread.shot"], required=False)


def check_snapask(scene, c):
    """A chat composer: + opens Camera / Photos / Files, Camera is tapped, the photo attaches, the prompt types, Send."""
    c.text(scene, "app", "", LIMITS["snapask.app"], required=False)
    c.text(scene, "photo", "", LIMITS["snapask.photo"])
    _texts(c, scene, "prompt", LIMITS["snapask.prompt"], LIMITS["snapask.line"])


def check_packcheck(scene, c):
    """The reply as a bag check: what it saw ticks in as teal chips, then what is missing slides in as coral rows."""
    c.text(scene, "app", "", LIMITS["packcheck.app"], required=False)
    c.text(scene, "title", "", LIMITS["packcheck.title"], required=False)
    c.text(scene, "haveHead", "", LIMITS["packcheck.haveHead"], required=False)
    c.text(scene, "missHead", "", LIMITS["packcheck.missHead"], required=False)
    _line_items(c, scene, "have", LIMITS["packcheck.have"], LIMITS["packcheck.haveItem"])
    _line_items(c, scene, "missing", LIMITS["packcheck.missing"], LIMITS["packcheck.missItem"])


def check_nightmorning(scene, c):
    """Two cards, a night one with a moon and a morning one with a sun; checkbox rows drop in and tick; a stamp slams."""
    for side in ("tonight", "morning"):
        node = scene.get(side)
        if not isinstance(node, dict):
            c.error(side, 'must be an object like {"head": "PACK TONIGHT", "items": ["Spare outfits", ...]}')
            continue
        c.text(node, "head", f"{side}.", LIMITS["nightmorning.head"])
        _line_items(c, node, "items", LIMITS["nightmorning.items"], LIMITS["nightmorning.item"])
    c.text(scene, "stamp", "", LIMITS["nightmorning.stamp"], required=False)


# ---------- AI Dad Hack #5 (ep105, two-parent to-do split): seesaw, taskpile, voicecup, dutyboard, sendshot ----------
def _side(c, scene, key, name_limit, items_key, items_limits, item_limit):
    node = scene.get(key)
    if not isinstance(node, dict):
        c.error(key, f'must be an object like {{"name": "PAPA", "{items_key}": ["Palengke", ...]}}')
        return
    c.text(node, "name", f"{key}.", name_limit)
    _line_items(c, node, items_key, items_limits, item_limit)


def _looks(c, scene, keys, required=False):
    """Who a drawn face is: "man" or "woman" (mom is drawn as a woman), so nobody is drawn as someone else."""
    for key in keys:
        if key in scene or required:
            if scene.get(key) not in ("man", "woman"):
                c.error(key, 'must be "man" or "woman" (draw every person as who they are)')


def check_seesaw(scene, c):
    """Result first: a seesaw tips under one side's task blocks, blocks hop across, the plank levels, a stamp slams."""
    c.text(scene, "line", "", LIMITS["seesaw.line"])
    for side in ("left", "right"):
        _side(c, scene, side, LIMITS["seesaw.name"], "blocks", LIMITS["seesaw.blocks"], LIMITS["seesaw.block"])
    c.text(scene, "stamp", "", LIMITS["seesaw.stamp"], required=False)


def check_taskpile(scene, c):
    """A brain dump: task tags tumble into a messy heap at odd angles, a counter climbs with them."""
    c.text(scene, "tag", "", LIMITS["taskpile.tag"], required=False)
    _icon_items(c, scene, "tasks", LIMITS["taskpile.tasks"], "name", LIMITS["taskpile.name"], LIMITS["taskpile.icon"])
    c.text(scene, "count", "", LIMITS["taskpile.count"], required=False)


def check_voicecup(scene, c):
    """Voice mode over coffee: the sound-wave button is tapped, an orb pulses, spoken lines float up as speech strips."""
    c.text(scene, "app", "", LIMITS["voicecup.app"], required=False)
    _line_items(c, scene, "said", LIMITS["voicecup.said"], LIMITS["voicecup.line"])
    c.text(scene, "chip", "", LIMITS["voicecup.chip"], required=False)


def check_dutyboard(scene, c):
    """The reply as a two-column duty board: each parent's rows drop in, a shared row spans both, a swap chip pops."""
    c.text(scene, "app", "", LIMITS["dutyboard.app"], required=False)
    c.text(scene, "title", "", LIMITS["dutyboard.title"], required=False)
    for side in ("left", "right"):
        _side(c, scene, side, LIMITS["dutyboard.name"], "items", LIMITS["dutyboard.items"], LIMITS["dutyboard.item"])
    if "together" in scene:
        _line_items(c, scene, "together", LIMITS["dutyboard.together"], LIMITS["dutyboard.togetherItem"])
    c.text(scene, "ask", "", LIMITS["dutyboard.ask"], required=False)
    _looks(c, scene, ("leftLook", "rightLook"), required=True)


def check_sendshot(scene, c):
    """A screenshot flash, the shot lands in a chat to the partner, a reply bubble and a reaction pop."""
    c.text(scene, "to", "", LIMITS["sendshot.to"])
    c.text(scene, "caption", "", LIMITS["sendshot.caption"], required=False)
    c.text(scene, "reply", "", LIMITS["sendshot.reply"])
    c.text(scene, "react", "", LIMITS["sendshot.react"], required=False)
    c.text(scene, "note", "", LIMITS["sendshot.note"], required=False)
    _looks(c, scene, ("toLook",), required=True)


# ---------- AI Dad Hack #6 (ep106, one-month letter): memjar, monthcal, nightmic, letterfold ----------
def check_memjar(scene, c):
    """A question to the viewer: the line rises, memory slips drop into a glass jar, then a fog rolls over them and a chip pops."""
    c.text(scene, "line", "", LIMITS["memjar.line"])
    _line_items(c, scene, "slips", LIMITS["memjar.slips"], LIMITS["memjar.slip"])
    c.text(scene, "fog", "", LIMITS["memjar.fog"], required=False)


def check_monthcal(scene, c):
    """A month calendar: day cells pop in a wave, marked days get an icon and a callout chip, then a stamp slams."""
    c.text(scene, "title", "", LIMITS["monthcal.title"], required=False)
    days = scene.get("days")
    if not (isinstance(days, int) and not isinstance(days, bool) and 28 <= days <= 31):
        c.error("days", "must be the number of days to draw, 28 to 31")
        days = 31
    for i, m in enumerate(c.entries(scene, "marks", "", LIMITS["monthcal.marks"])):
        if not (isinstance(m, dict) and isinstance(m.get("day"), int) and not isinstance(m.get("day"), bool) and 1 <= m["day"] <= days):
            c.error(f"marks[{i}]", f"must be like {{\"day\": 1..{days}, \"icon\": \"😊\", \"label\": \"First smile\"}}")
            continue
        c.text(m, "label", f"marks[{i}].", LIMITS["monthcal.label"])
        c.text(m, "icon", f"marks[{i}].", LIMITS["monthcal.icon"], required=False)
    c.text(scene, "stamp", "", LIMITS["monthcal.stamp"], required=False)


def check_nightmic(scene, c):
    """Night dictation: a dark room with a moon and a sleeping crib, the mic is tapped, dictated lines fill the input, Send."""
    c.text(scene, "app", "", LIMITS["nightmic.app"], required=False)
    _line_items(c, scene, "lines", LIMITS["nightmic.lines"], LIMITS["nightmic.line"])
    c.text(scene, "chip", "", LIMITS["nightmic.chip"], required=False)


def check_letterfold(scene, c):
    """The reply as a letter: it slides out of an envelope, the lines write in under a pen, the sign, a heart seal, a note."""
    c.text(scene, "tag", "", LIMITS["letterfold.tag"], required=False)
    c.text(scene, "greet", "", LIMITS["letterfold.greet"])
    _line_items(c, scene, "lines", LIMITS["letterfold.lines"], LIMITS["letterfold.line"])
    c.text(scene, "sign", "", LIMITS["letterfold.sign"])
    c.text(scene, "note", "", LIMITS["letterfold.note"], required=False)


# ---------- AI Dad Hack #7 (ep107, one-handed standup): onehand, armmic, standup3, callread ----------
def check_onehand(scene, c):
    """A funny baby moment: the line rises, a laptop with a team chat, a baby's hand grabs dad's finger, gibberish types."""
    c.text(scene, "line", "", LIMITS["onehand.line"])
    c.text(scene, "typed", "", LIMITS["onehand.typed"])
    c.text(scene, "chip", "", LIMITS["onehand.chip"], required=False)
    c.text(scene, "note", "", LIMITS["onehand.note"], required=False)


def check_armmic(scene, c):
    """Dictation with a baby on one arm: a swaddled baby on the left, a phone on the right, the mic pulses, lines fill in, Send."""
    c.text(scene, "app", "", LIMITS["armmic.app"], required=False)
    _line_items(c, scene, "lines", LIMITS["armmic.lines"], LIMITS["armmic.line"])
    c.text(scene, "chip", "", LIMITS["armmic.chip"], required=False)
    c.text(scene, "safe", "", LIMITS["armmic.safe"], required=False)


def check_standup3(scene, c):
    """The reply as a standup: a long grey ramble squeezes into a card, three labeled rows flip in, a stamp, a note."""
    c.text(scene, "title", "", LIMITS["standup3.title"], required=False)
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["standup3.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"label": "TODAY", "text": "Fixing the export bug."}')
            continue
        c.text(r, "label", f"rows[{i}].", LIMITS["standup3.label"])
        c.text(r, "text", f"rows[{i}].", LIMITS["standup3.text"])
    c.text(scene, "stamp", "", LIMITS["standup3.stamp"], required=False)
    c.text(scene, "note", "", LIMITS["standup3.note"], required=False)


def check_callread(scene, c):
    """A video call: teammate tiles, the parent's tile with the baby on one arm, the lines light up as they are read, reactions."""
    c.text(scene, "title", "", LIMITS["callread.title"], required=False)
    if "names" in scene:
        _line_items(c, scene, "names", LIMITS["callread.names"], LIMITS["callread.name"])
    _line_items(c, scene, "lines", LIMITS["callread.lines"], LIMITS["callread.line"])
    c.text(scene, "react", "", LIMITS["callread.react"], required=False)
    c.text(scene, "chip", "", LIMITS["callread.chip"], required=False)
    _looks(c, scene, ("look",), required=True)


# ---------- Dad Lesson #1 (ep201, lungad vs suka): askcard, shirtspot, splitflow, facegrid, flagstack, refcard, pediacard ----------
def check_askcard(scene, c):
    """The hook question, then two term tiles (teal left, coral right) and a not-equal sign that pops between them."""
    c.text(scene, "ask", "", LIMITS["askcard.ask"])
    for key in ("left", "right"):
        c.text(scene, key, "", LIMITS["askcard.side"])
    c.text(scene, "sign", "", LIMITS["askcard.sign"], required=False)
    c.text(scene, "note", "", LIMITS["askcard.note"], required=False)


def check_shirtspot(scene, c):
    """A dad's shirt: chips tick in (what just happened), a wet spot spreads with drips, then a worried thought bubble."""
    c.text(scene, "tag", "", LIMITS["shirtspot.tag"], required=False)
    if "chips" in scene:
        for i, chip in enumerate(c.entries(scene, "chips", "", LIMITS["shirtspot.chips"])):
            if not (isinstance(chip, dict) and is_text(chip.get("text")) and len(chip["text"]) <= LIMITS["shirtspot.chip"]):
                c.error(f"chips[{i}]", f"must be like {{\"text\": up to {LIMITS['shirtspot.chip']} characters, \"at\": \"c0\"}}")
    c.text(scene, "spot", "", LIMITS["shirtspot.spot"])
    c.text(scene, "thought", "", LIMITS["shirtspot.thought"], required=False)


def check_splitflow(scene, c):
    """Two panels side by side for a confusable pair: a stomach doodle with a calm or forceful arrow, then the lines."""
    for side in ("left", "right"):
        node = scene[side]
        if not isinstance(node, dict):
            c.error(side, "must be an object like {\"title\": \"LUNGAD\", \"art\": \"calm\", \"lines\": [{\"text\": \"...\"}]}")
            continue
        c.text(node, "title", f"{side}.", LIMITS["splitflow.title"])
        c.text(node, "tag", f"{side}.", LIMITS["splitflow.tag"], required=False)
        if node.get("art", "calm") not in ("calm", "force"):
            c.error(f"{side}.art", 'must be "calm" (a gentle wavy arrow) or "force" (a big arrow with squeeze marks)')
        for i, line in enumerate(c.entries(node, "lines", f"{side}.", LIMITS["splitflow.lines"])):
            if not (isinstance(line, dict) and is_text(line.get("text")) and len(line["text"]) <= LIMITS["splitflow.line"]):
                c.error(f"{side}.lines[{i}]", f"must be like {{\"text\": up to {LIMITS['splitflow.line']} characters, \"at\": \"c1\"}}")


def check_facegrid(scene, c):
    """A line, a grid of doodle baby faces popping in (it's common), then a track that fills (it gets better)."""
    c.text(scene, "line", "", LIMITS["facegrid.line"])
    low, high = LIMITS["facegrid.faces"]
    if not (isinstance(scene["faces"], int) and not isinstance(scene["faces"], bool) and low <= scene["faces"] <= high):
        c.error("faces", f"must be a whole number of faces from {low} to {high}")
    c.text(scene, "track", "", LIMITS["facegrid.track"], required=False)
    for key in ("from", "to"):
        c.text(scene, key, "", LIMITS["facegrid.end"], required=False)


def check_flagstack(scene, c):
    """Red-flag cards with a waving coral flag and a source chip each, then a banner that slams in."""
    c.text(scene, "title", "", LIMITS["flagstack.title"], required=False)
    for i, f in enumerate(c.entries(scene, "flags", "", LIMITS["flagstack.flags"])):
        if not isinstance(f, dict):
            c.error(f"flags[{i}]", "must be an object like {\"text\": \"May dugo\", \"src\": \"AAP\", \"at\": \"c2\"}")
            continue
        c.text(f, "text", f"flags[{i}].", LIMITS["flagstack.text"])
        c.text(f, "src", f"flags[{i}].", LIMITS["flagstack.src"])
    c.text(scene, "banner", "", LIMITS["flagstack.banner"], required=False)


def check_refcard(scene, c):
    """The sources scene: a headline, a numbered references card (each source ticks), "checked MM/YYYY", a links chip."""
    c.text(scene, "headline", "", LIMITS["refcard.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["refcard.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", "must be an object like {\"name\": \"AAP\", \"detail\": \"HealthyChildren.org\"}")
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["refcard.name"])
        c.text(r, "detail", f"refs[{i}].", LIMITS["refcard.detail"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["refcard.chip"], required=False)


def check_pediacard(scene, c):
    """The closing teal card: a tag with a beating heart, then up to three lines that land one by one."""
    c.text(scene, "tag", "", LIMITS["pediacard.tag"])
    for i, line in enumerate(c.entries(scene, "lines", "", LIMITS["pediacard.lines"])):
        if not (isinstance(line, dict) and is_text(line.get("text")) and len(line["text"]) <= LIMITS["pediacard.line"]):
            c.error(f"lines[{i}]", f"must be like {{\"text\": up to {LIMITS['pediacard.line']} characters, \"at\": \"c1\"}}")


# ---------- Dad Lesson #2 (ep202, colic): checkcry, duskroom, ruleof3, cuebaby, monthpath, soothekit, breakcard, alertladder, shelfrefs, heartnote ----------
def _items(scene, c, key, limits, limit, label, extra=()):
    """A list of {"text", "at"} entries (plus optional extra text keys) with one text limit."""
    for i, item in enumerate(c.entries(scene, key, "", limits)):
        if not (isinstance(item, dict) and is_text(item.get("text")) and len(item["text"]) <= limit):
            c.error(f"{key}[{i}]", f"must be like {{\"text\": up to {limit} characters, \"at\": \"c1\"}} ({label})")


def check_checkcry(scene, c):
    """Hook: check chips tick in (fed, clean diaper...), then a big crying baby doodle with tears and the question."""
    c.text(scene, "ask", "", LIMITS["checkcry.ask"])
    _items(scene, c, "checks", LIMITS["checkcry.checks"], LIMITS["checkcry.check"], "each gets a ✓")


def check_duskroom(scene, c):
    """A window where the sun sets and the moon rises, a wall clock, a crib with sound waves, a thought bubble, a chip."""
    c.text(scene, "time", "", LIMITS["duskroom.time"])
    for key in ("tag", "bubble", "chip"):
        c.text(scene, key, "", LIMITS[f"duskroom.{key}"], required=False)


def check_ruleof3(scene, c):
    """A title, a note line, then up to three big counter tiles that count up (the rule of threes), and a source chip."""
    c.text(scene, "title", "", LIMITS["ruleof3.title"])
    for i, tile in enumerate(c.entries(scene, "tiles", "", LIMITS["ruleof3.tiles"])):
        if not isinstance(tile, dict):
            c.error(f"tiles[{i}]", 'must be an object like {"big": "3+", "label": "ORAS/ARAW", "at": "c2"}')
            continue
        c.text(tile, "big", f"tiles[{i}].", LIMITS["ruleof3.big"])
        c.text(tile, "label", f"tiles[{i}].", LIMITS["ruleof3.label"])
    c.text(scene, "note", "", LIMITS["ruleof3.note"], required=False)
    c.text(scene, "src", "", LIMITS["ruleof3.src"], required=False)


def check_cuebaby(scene, c):
    """A crying baby doodle in the middle; cue tags pop in around it with leader lines (signs to look for)."""
    c.text(scene, "line", "", LIMITS["cuebaby.line"])
    _items(scene, c, "cues", LIMITS["cuebaby.cues"], LIMITS["cuebaby.cue"], "a tag around the baby")
    c.text(scene, "src", "", LIMITS["cuebaby.src"], required=False)


def check_monthpath(scene, c):
    """A winding dotted path from a start label to an end label with a sun; a dot walks it; an optional note chip."""
    c.text(scene, "line", "", LIMITS["monthpath.line"], required=False)
    for key in ("from", "to"):
        c.text(scene, key, "", LIMITS["monthpath.end"])
    c.text(scene, "note", "", LIMITS["monthpath.note"], required=False)
    c.text(scene, "src", "", LIMITS["monthpath.src"], required=False)


SOOTHE_ICONS = ("hold", "noise", "pacifier")


def check_soothekit(scene, c):
    """Tool cards drop in, each with a doodle (arms rocking, a fan with sound waves, a pacifier) and a line."""
    c.text(scene, "title", "", LIMITS["soothekit.title"], required=False)
    for i, tool in enumerate(c.entries(scene, "tools", "", LIMITS["soothekit.tools"])):
        if not isinstance(tool, dict):
            c.error(f"tools[{i}]", 'must be an object like {"icon": "hold", "text": "Karga + hele", "at": "c1"}')
            continue
        if tool.get("icon") not in SOOTHE_ICONS:
            c.error(f"tools[{i}].icon", f"must be one of {', '.join(SOOTHE_ICONS)}")
        c.text(tool, "text", f"tools[{i}].", LIMITS["soothekit.text"])
    c.text(scene, "src", "", LIMITS["soothekit.src"], required=False)


def check_breakcard(scene, c):
    """For the parent: a teal card with a crib and a door that swings, numbered steps, then a dark warning card slams in."""
    c.text(scene, "tag", "", LIMITS["breakcard.tag"])
    _items(scene, c, "steps", LIMITS["breakcard.steps"], LIMITS["breakcard.step"], "a numbered step")
    c.text(scene, "warn", "", LIMITS["breakcard.warn"])
    c.text(scene, "src", "", LIMITS["breakcard.src"], required=False)


def check_alertladder(scene, c):
    """Red flags in tiers: an "er" tier (siren) and a "pedia" tier (stethoscope), each with its flags and a source chip."""
    c.text(scene, "title", "", LIMITS["alertladder.title"], required=False)
    for i, tier in enumerate(c.entries(scene, "tiers", "", LIMITS["alertladder.tiers"])):
        if not isinstance(tier, dict):
            c.error(f"tiers[{i}]", 'must be an object like {"label": "PEDIA AGAD", "tone": "pedia", "flags": [...]}')
            continue
        c.text(tier, "label", f"tiers[{i}].", LIMITS["alertladder.label"])
        if tier.get("tone") not in ("er", "pedia"):
            c.error(f"tiers[{i}].tone", 'must be "er" (emergency, siren) or "pedia" (see the pedia, stethoscope)')
        c.text(tier, "src", f"tiers[{i}].", LIMITS["alertladder.src"])
        _items(tier, c, "flags", LIMITS["alertladder.flags"], LIMITS["alertladder.text"], f"tiers[{i}] flag")


def check_shelfrefs(scene, c):
    """The sources scene as a stack of books: each source drops onto the stack with a number and a tick; a links chip."""
    c.text(scene, "headline", "", LIMITS["shelfrefs.headline"], required=False)
    for i, b in enumerate(c.entries(scene, "books", "", LIMITS["shelfrefs.books"])):
        if not isinstance(b, dict):
            c.error(f"books[{i}]", 'must be an object like {"name": "AAP", "detail": "HealthyChildren.org"}')
            continue
        c.text(b, "name", f"books[{i}].", LIMITS["shelfrefs.name"])
        c.text(b, "detail", f"books[{i}].", LIMITS["shelfrefs.detail"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["shelfrefs.chip"], required=False)


def check_heartnote(scene, c):
    """The closing teal note taped to the page: a heart draws itself by the tag, lines land, an optional stamp thumps."""
    c.text(scene, "tag", "", LIMITS["heartnote.tag"])
    _items(scene, c, "lines", LIMITS["heartnote.lines"], LIMITS["heartnote.line"], "*amber* markup")
    c.text(scene, "stamp", "", LIMITS["heartnote.stamp"], required=False)


# ---------- Dad Lesson #3 (ep203, light-show videos): swirlhook, feedscroll, agegate, swapcards, lolacall, pinboard, stethnote ----------
def check_swirlhook(scene, c):
    """Hook: a phone whose screen swirls with rainbow rings; a crying baby face beside it goes calm at calmAt; the ask lands."""
    c.text(scene, "tag", "", LIMITS["swirlhook.tag"], required=False)
    c.text(scene, "ask", "", LIMITS["swirlhook.ask"])


def check_feedscroll(scene, c):
    """A phone feed scrolls video thumbnails with view counts; a dad doodle with a thought bubble; a chip."""
    for i, th in enumerate(c.entries(scene, "thumbs", "", LIMITS["feedscroll.thumbs"])):
        if not isinstance(th, dict):
            c.error(f"thumbs[{i}]", 'must be an object like {"title": "Hypnotic baby lights", "views": "12M views"}')
            continue
        c.text(th, "title", f"thumbs[{i}].", LIMITS["feedscroll.title"])
        c.text(th, "views", f"thumbs[{i}].", LIMITS["feedscroll.views"], required=False)
    for key in ("bubble", "chip"):
        c.text(scene, key, "", LIMITS[f"feedscroll.{key}"], required=False)


def check_agegate(scene, c):
    """Age gates: each a bar with an age label, a crossed-out phone and the rule, plus its source badge; an optional note."""
    c.text(scene, "title", "", LIMITS["agegate.title"], required=False)
    for i, g in enumerate(c.entries(scene, "gates", "", LIMITS["agegate.gates"])):
        if not isinstance(g, dict):
            c.error(f"gates[{i}]", 'must be an object like {"age": "WALA PANG 1 TAON", "text": "Wala munang screen", "src": "WHO", "at": "c1"}')
            continue
        for key in ("age", "text", "src"):
            c.text(g, key, f"gates[{i}].", LIMITS[f"agegate.{key}"])
        c.text(g, "sub", f"gates[{i}].", LIMITS["agegate.sub"], required=False)
    c.text(scene, "note", "", LIMITS["agegate.note"], required=False)
    c.text(scene, "noteSrc", "", LIMITS["agegate.src"], required=False)


SWAP_ICONS = ("book", "tummy", "floor")


def check_swapcards(scene, c):
    """Cards that start as a crossed-out phone and flip to an activity doodle (a book, tummy time, floor play)."""
    c.text(scene, "title", "", LIMITS["swapcards.title"], required=False)
    for i, card in enumerate(c.entries(scene, "cards", "", LIMITS["swapcards.cards"])):
        if not isinstance(card, dict):
            c.error(f"cards[{i}]", 'must be an object like {"icon": "book", "text": "Kwento + basa", "at": "c1"}')
            continue
        if card.get("icon") not in SWAP_ICONS:
            c.error(f"cards[{i}].icon", f"must be one of {', '.join(SWAP_ICONS)}")
        c.text(card, "text", f"cards[{i}].", LIMITS["swapcards.text"])
        c.text(card, "sub", f"cards[{i}].", LIMITS["swapcards.sub"], required=False)
    c.text(scene, "src", "", LIMITS["swapcards.src"], required=False)


def check_lolacall(scene, c):
    """A phone rings, a video call opens on a waving grandparent, hearts float up, an OK badge stamps in at okAt."""
    c.text(scene, "tag", "", LIMITS["lolacall.tag"], required=False)
    c.text(scene, "name", "", LIMITS["lolacall.name"])
    c.text(scene, "src", "", LIMITS["lolacall.src"], required=False)


def check_pinboard(scene, c):
    """The sources scene as a cork board: numbered index cards get pinned up one by one with a tick; a links chip."""
    c.text(scene, "headline", "", LIMITS["pinboard.headline"], required=False)
    for i, p in enumerate(c.entries(scene, "pins", "", LIMITS["pinboard.pins"])):
        if not isinstance(p, dict):
            c.error(f"pins[{i}]", 'must be an object like {"name": "WHO", "detail": "Under-5 guidelines, 2019"}')
            continue
        c.text(p, "name", f"pins[{i}].", LIMITS["pinboard.name"])
        c.text(p, "detail", f"pins[{i}].", LIMITS["pinboard.detail"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["pinboard.chip"], required=False)


def check_stethnote(scene, c):
    """The closing note: a stethoscope draws itself around a heart, lines land on a teal card."""
    c.text(scene, "tag", "", LIMITS["stethnote.tag"])
    _items(scene, c, "lines", LIMITS["stethnote.lines"], LIMITS["stethnote.line"], "*amber* markup")


# ---------- Dad Lesson #4 (ep204, hiccups): hichook, threadhead, normalnote, feedpause, sourcescan, flagsplit, refclip, armscard ----------
def check_hichook(scene, c):
    """Hook: a baby face jolts with each hiccup, "HIK!" bubbles pop out around it; the ask lands."""
    c.text(scene, "tag", "", LIMITS["hichook.tag"], required=False)
    c.text(scene, "ask", "", LIMITS["hichook.ask"])


def check_threadhead(scene, c):
    """A big baby head where a red thread draws itself across the forehead, a question bubble, then a chip."""
    for key in ("label", "bubble", "chip"):
        c.text(scene, key, "", LIMITS[f"threadhead.{key}"], required=False)


def _src_items(scene, c, key, limits, text_limit, src_limit, example, src_required=False):
    for i, it in enumerate(c.entries(scene, key, "", limits)):
        if not isinstance(it, dict):
            c.error(f"{key}[{i}]", f"must be an object like {example}")
            continue
        c.text(it, "text", f"{key}[{i}].", text_limit)
        c.text(it, "src", f"{key}[{i}].", src_limit, required=src_required)


def check_normalnote(scene, c):
    """A notebook page titled with a big check: lines get ticked one by one with their source chips; a stopwatch chip."""
    c.text(scene, "title", "", LIMITS["normalnote.title"], required=False)
    _src_items(scene, c, "items", LIMITS["normalnote.items"], LIMITS["normalnote.text"], LIMITS["normalnote.src"],
               '{"text": "Normal sa newborns", "src": "MedlinePlus", "at": "c0"}')
    c.text(scene, "timer", "", LIMITS["normalnote.timer"], required=False)


FEEDPAUSE_ICONS = ("pos", "burp", "calm", "paci")


def check_feedpause(scene, c):
    """A bottle tips away (feed paused) and action bubbles pop around it: change position, burp, calm, pacifier; a tip strip."""
    c.text(scene, "title", "", LIMITS["feedpause.title"], required=False)
    for i, a in enumerate(c.entries(scene, "actions", "", LIMITS["feedpause.actions"])):
        if not isinstance(a, dict):
            c.error(f"actions[{i}]", 'must be an object like {"icon": "burp", "text": "I-burp", "at": "c0"}')
            continue
        if a.get("icon") not in FEEDPAUSE_ICONS:
            c.error(f"actions[{i}].icon", f"must be one of {', '.join(FEEDPAUSE_ICONS)}")
        c.text(a, "text", f"actions[{i}].", LIMITS["feedpause.text"])
        c.text(a, "src", f"actions[{i}].", LIMITS["feedpause.src"], required=False)
    c.text(scene, "tip", "", LIMITS["feedpause.tip"], required=False)
    c.text(scene, "tipSrc", "", LIMITS["feedpause.tipSrc"], required=False)


def check_sourcescan(scene, c):
    """A magnifier glides over source cards looking for something and finds nothing ("?"); then a result line lands."""
    c.text(scene, "title", "", LIMITS["sourcescan.title"], required=False)
    for i, n in enumerate(c.entries(scene, "names", "", LIMITS["sourcescan.names"])):
        if not (is_text(n) and len(n) <= LIMITS["sourcescan.name"]):
            c.error(f"names[{i}]", f"must be text up to {LIMITS['sourcescan.name']} characters")
    c.text(scene, "result", "", LIMITS["sourcescan.result"])
    c.text(scene, "resultSrc", "", LIMITS["sourcescan.resultSrc"], required=False)


def check_flagsplit(scene, c):
    """Red flags in two lanes: a coral siren lane (emergency) and a teal phone lane (talk to the pedia), each row with a source."""
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["flagsplit.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "EMERGENCY AGAD", "tone": "er", "items": [...]}')
            continue
        if g.get("tone") not in ("er", "pedia"):
            c.error(f"groups[{i}].tone", "must be er or pedia")
        c.text(g, "label", f"groups[{i}].", LIMITS["flagsplit.label"])
        _src_items(g, c, "items", LIMITS["flagsplit.items"], LIMITS["flagsplit.text"], LIMITS["flagsplit.src"],
                   '{"text": "Hirap huminga", "src": "Seattle Children\'s", "at": "c1"}', src_required=True)


def check_refclip(scene, c):
    """The sources scene as a clipboard: numbered reference lines write in with ticks, a checked-date stamp, a links chip."""
    c.text(scene, "headline", "", LIMITS["refclip.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["refclip.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP · HealthyChildren", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["refclip.name"])
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["refclip.chip"], required=False)


def check_armscard(scene, c):
    """The closing note: two arms cradle a sleeping baby above a teal card; a heart rises; lines land on the card."""
    c.text(scene, "tag", "", LIMITS["armscard.tag"])
    _items(scene, c, "lines", LIMITS["armscard.lines"], LIMITS["armscard.line"], "*amber* markup")


# ---------- Dad Lesson #5 (ep205, burping): pathook, airbelly, burphold, burpclock, bikelegs, pediaalarm, tickrefs, wavebye ----------
BURPHOLD_POSES = ("shoulder", "lap", "facedown")


def _chips(scene, c, key, limits, text_limit, src_limit):
    for i, it in enumerate(c.entries(scene, key, "", limits)):
        if not isinstance(it, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"text": "baba, hindi leeg", "src": "AAP", "warn": true, "at": "c1"}')
            continue
        c.text(it, "text", f"{key}[{i}].", text_limit)
        c.text(it, "src", f"{key}[{i}].", src_limit, required=False)
        if "warn" in it and not isinstance(it["warn"], bool):
            c.error(f"{key}[{i}].warn", "must be true or false")


def check_pathook(scene, c):
    """Hook: the onesie baby, upright and fussy, while dad's hand pats her back; an empty speech bubble wobbles; the ask lands."""
    c.text(scene, "tag", "", LIMITS["pathook.tag"], required=False)
    c.text(scene, "ask", "", LIMITS["pathook.ask"])


def check_airbelly(scene, c):
    """A onesie tummy where air bubbles rise; a cause card with its source; a chip; then sign chips pop in a row."""
    c.text(scene, "title", "", LIMITS["airbelly.title"], required=False)
    c.text(scene, "cause", "", LIMITS["airbelly.cause"])
    c.text(scene, "causeSrc", "", LIMITS["airbelly.causeSrc"], required=False)
    c.text(scene, "chip", "", LIMITS["airbelly.chip"], required=False)
    if "signs" in scene:
        for i, s in enumerate(c.entries(scene, "signs", "", LIMITS["airbelly.signs"])):
            if not (is_text(s) and len(s) <= LIMITS["airbelly.sign"]):
                c.error(f"signs[{i}]", f"must be text up to {LIMITS['airbelly.sign']} characters")
    c.text(scene, "signsSrc", "", LIMITS["airbelly.signsSrc"], required=False)


def check_burphold(scene, c):
    """One burp hold drawn with dad's hands: the onesie baby over the shoulder, sitting on the lap or face down across
    it; a hand pats, the face goes from fussy to happy and a BURP! bubble pops at burpAt; chips (warn = red)."""
    if scene.get("pose") not in BURPHOLD_POSES:
        c.error("pose", f"must be one of {', '.join(BURPHOLD_POSES)}")
    c.text(scene, "title", "", LIMITS["burphold.title"])
    _chips(scene, c, "chips", LIMITS["burphold.chips"], LIMITS["burphold.text"], LIMITS["burphold.src"])


def check_burpclock(scene, c):
    """When to burp: a bottle with ounce marks that fills, dad's hand on it; cards land; a timer chip."""
    c.text(scene, "title", "", LIMITS["burpclock.title"], required=False)
    _items(scene, c, "cards", LIMITS["burpclock.cards"], LIMITS["burpclock.card"], "*amber* markup")
    c.text(scene, "timer", "", LIMITS["burpclock.timer"], required=False)
    c.text(scene, "timerSrc", "", LIMITS["burpclock.timerSrc"], required=False)


def check_bikelegs(scene, c):
    """No burp? A stamp; the onesie baby on her back, dad's hand rubs her tummy, then his hands hold her ankles and
    pedal slowly (a dashed loop, bike wheels sketch in and fade); bubbles out and a happy face at reliefAt; chips."""
    c.text(scene, "stamp", "", LIMITS["bikelegs.stamp"])
    _chips(scene, c, "chips", LIMITS["bikelegs.chips"], LIMITS["bikelegs.text"], LIMITS["bikelegs.src"])


def check_pediaalarm(scene, c):
    """Red flags: a pulsing coral alarm card, flag rows slide in, a source chip; then a quieter teal note."""
    c.text(scene, "label", "", LIMITS["pediaalarm.label"])
    _items(scene, c, "items", LIMITS["pediaalarm.items"], LIMITS["pediaalarm.item"], "one red flag")
    c.text(scene, "src", "", LIMITS["pediaalarm.src"], required=False)
    c.text(scene, "note", "", LIMITS["pediaalarm.note"], required=False)
    c.text(scene, "noteSrc", "", LIMITS["pediaalarm.noteSrc"], required=False)


def check_tickrefs(scene, c):
    """The sources scene: a numbered references card, each source writes in and a check mark ticks; a date stamp; a chip."""
    c.text(scene, "headline", "", LIMITS["tickrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["tickrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP · HealthyChildren", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["tickrefs.name"])
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["tickrefs.chip"], required=False)


def check_wavebye(scene, c):
    """The closing teal card; under it the onesie baby's happy face and dad's hand waving."""
    c.text(scene, "tag", "", LIMITS["wavebye.tag"])
    _items(scene, c, "lines", LIMITS["wavebye.lines"], LIMITS["wavebye.line"], "*amber* markup")



# ---------- Dad Lesson #6 (ep206, startle reflex): startlepov, nightsearch, moroname, triggertiles, fadecurve, swaddlecheck, stoplight, stamprefs, nightlight ----------
TRIGGER_ICONS = ("head", "sound", "down")
STOPLIGHT_TONES = ("now", "talk")


def check_startlepov(scene, c):
    """Hook: a crib at night; dad's hands lower the baby onto her back; at jumpAt her arms and legs fly out, eyes wide, a
    "!" burst and the crib shakes; then she cries; the ask lands."""
    c.text(scene, "tag", "", LIMITS["startlepov.tag"], required=False)
    c.text(scene, "ask", "", LIMITS["startlepov.ask"])


def check_nightsearch(scene, c):
    """The dad moment: a night room, a crib where the baby (with a bow and a name tag) jolts now and then; a phone
    search bar types the query, result lines load, one result highlights; a thought chip."""
    c.text(scene, "name", "", LIMITS["nightsearch.name"], required=False)
    c.text(scene, "query", "", LIMITS["nightsearch.query"])
    c.text(scene, "result", "", LIMITS["nightsearch.result"], required=False)
    c.text(scene, "chip", "", LIMITS["nightsearch.chip"], required=False)


def check_moroname(scene, c):
    """The name of the thing on a label tape, an aka line; a baby on her back acts out each step (arms open, arms back,
    cry) as its chip lands; a "normal" chip with its source."""
    c.text(scene, "name", "", LIMITS["moroname.name"])
    c.text(scene, "aka", "", LIMITS["moroname.aka"], required=False)
    c.text(scene, "chip", "", LIMITS["moroname.chip"], required=False)
    c.text(scene, "chipSrc", "", LIMITS["moroname.chipSrc"], required=False)
    _items(scene, c, "steps", LIMITS["moroname.steps"], LIMITS["moroname.step"], "step 1 opens the arms, 2 brings them back, 3 cries")


def check_triggertiles(scene, c):
    """Trigger tiles flip in, each with a moving icon (head tips back, sound waves, a down arrow onto a mattress) and a
    "!" flash; each with its source."""
    c.text(scene, "title", "", LIMITS["triggertiles.title"], required=False)
    for i, it in enumerate(c.entries(scene, "tiles", "", LIMITS["triggertiles.tiles"])):
        if not isinstance(it, dict):
            c.error(f"tiles[{i}]", 'must be an object like {"icon": "sound", "text": "Malakas na tunog", "src": "AAP", "at": "c1"}')
            continue
        if it.get("icon") not in TRIGGER_ICONS:
            c.error(f"tiles[{i}].icon", f"must be one of {', '.join(TRIGGER_ICONS)}")
        c.text(it, "text", f"tiles[{i}].", LIMITS["triggertiles.text"])
        c.text(it, "src", f"tiles[{i}].", LIMITS["triggertiles.src"], required=False)


def check_fadecurve(scene, c):
    """A month axis (0-6) and a curve that draws itself, peaks and fades out dashed; pins drop on months; a note chip."""
    c.text(scene, "title", "", LIMITS["fadecurve.title"], required=False)
    for i, p in enumerate(c.entries(scene, "pins", "", LIMITS["fadecurve.pins"])):
        if not isinstance(p, dict):
            c.error(f"pins[{i}]", 'must be an object like {"month": 1, "label": "Peak: first month", "at": "c0"}')
            continue
        if not (is_number(p.get("month")) and 0 <= p["month"] <= 6):
            c.error(f"pins[{i}].month", "must be a number from 0 to 6")
        c.text(p, "label", f"pins[{i}].", LIMITS["fadecurve.label"])
    c.text(scene, "src", "", LIMITS["fadecurve.src"], required=False)
    c.text(scene, "note", "", LIMITS["fadecurve.note"], required=False)


def check_swaddlecheck(scene, c):
    """A blanket diamond; the baby lies on it and the corners fold in (wrapAt) until she sleeps; checklist rows tick in
    (warn = red)."""
    c.text(scene, "title", "", LIMITS["swaddlecheck.title"], required=False)
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["swaddlecheck.rows"])):
        if not (isinstance(r, dict) and is_text(r.get("text")) and len(r["text"]) <= LIMITS["swaddlecheck.row"]):
            c.error(f"rows[{i}]", f'must be like {{"text": up to {LIMITS["swaddlecheck.row"]} characters, "warn": true, "at": "c1"}}')
        elif "warn" in r and not isinstance(r["warn"], bool):
            c.error(f"rows[{i}].warn", "must be true or false")
    c.text(scene, "src", "", LIMITS["swaddlecheck.src"], required=False)


def check_stoplight(scene, c):
    """Red flags by a doodle stoplight: the red lamp lights for the "now" tier, the amber lamp for the "talk" tier; each
    tier's rows slide in beside it, with its source."""
    c.text(scene, "title", "", LIMITS["stoplight.title"], required=False)
    for i, g in enumerate(c.entries(scene, "tiers", "", LIMITS["stoplight.tiers"])):
        if not isinstance(g, dict):
            c.error(f"tiers[{i}]", 'must be an object like {"tone": "now", "label": "PEDIA AGAD", "items": [...], "src": "AAP"}')
            continue
        if g.get("tone") not in STOPLIGHT_TONES:
            c.error(f"tiers[{i}].tone", f"must be one of {', '.join(STOPLIGHT_TONES)}")
        c.text(g, "label", f"tiers[{i}].", LIMITS["stoplight.label"])
        c.text(g, "src", f"tiers[{i}].", LIMITS["stoplight.src"], required=False)
        _items(g, c, "items", LIMITS["stoplight.items"], LIMITS["stoplight.item"], f"tiers[{i}] red flag")


def check_stamprefs(scene, c):
    """The sources scene: library cards slide into a numbered references card and a rubber stamp thumps a check on each;
    a "checked MM/YYYY" date; a chip."""
    c.text(scene, "headline", "", LIMITS["stamprefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["stamprefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "MedlinePlus (NIH)", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["stamprefs.name"])
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["stamprefs.chip"], required=False)


def check_nightlight(scene, c):
    """The closing teal card; under it a swaddled baby asleep in a crib by a glowing night lamp, z's and a heart."""
    c.text(scene, "tag", "", LIMITS["nightlight.tag"])
    _items(scene, c, "lines", LIMITS["nightlight.lines"], LIMITS["nightlight.line"], "*amber* markup")

TIME_IN_TEXT = re.compile(r"(\d{1,2}):(\d{2})(?::(\d{2}))?")
PROP_KINDS = {"clock": "an analog clock whose hands race (time passing); optional label like \"3:00 am\"",
              "source": "a document card naming a source, with a highlighter swipe; stacks with other sources",
              "sleep": "a sleepy crescent moon that rocks, with z's floating up and twinkling stars; optional label"}
PROP_PLACES = ("top", "center")


def check_hook(scene, c):
    if "output" in scene:
        c.text(scene, "output", "", LIMITS["hook.output"])
        c.has_beat(scene, "outputAt", "")


def check_props(scene, c):
    """Optional on every type: extra visuals for stretches where the voice talks over a still screen."""
    if "props" not in scene:
        return
    for i, prop in enumerate(c.entries(scene, "props", "", LIMITS["props"])):
        where = f"props[{i}]."
        if not isinstance(prop, dict) or prop.get("kind") not in PROP_KINDS:
            c.error(f"props[{i}]", f"must be an object with \"kind\" one of {list(PROP_KINDS)}")
            continue
        c.has_beat(prop, "at", where)
        if prop["kind"] in ("clock", "sleep"):
            c.text(prop, "label", where, LIMITS["prop.label"], required=False)
            if prop.get("place", "top") not in PROP_PLACES:
                c.error(f"{where}place", f"must be one of {list(PROP_PLACES)}")
        else:
            c.text(prop, "name", where, LIMITS["source.name"])
            c.text(prop, "detail", where, LIMITS["source.detail"], required=False)


def check_looks(scene, c):
    """Optional motion / transition / bg names (see MOTIONS, TRANSITIONS, BGS)."""
    for key, pool in (("motion", MOTIONS), ("transition", TRANSITIONS), ("bg", BGS)):
        if key in scene and scene[key] not in pool:
            c.error(key, f"must be one of {list(pool)}")


CLIP_FILE = re.compile(r"[\w.-]+\.(mp4|webm|mov)")
CLIP_PLACES = ("card", "full", "char-l", "char-c", "char-r")  # char-*: transparent character overlays (Clawd acts)
MAX_CLIPS = 3


def check_clips(scene, c):
    """Optional on every type: video clips (OpenMotion exports, HyperFrames renders) from episodes/epNN/clips/."""
    clips = scene.get("clips")
    if clips is None:
        return
    if not isinstance(clips, list) or not 1 <= len(clips) <= MAX_CLIPS:
        return c.error("clips", f"must be a list of 1 to {MAX_CLIPS} clips")
    for i, clip in enumerate(clips):
        where = f"clips[{i}]"
        if not isinstance(clip, dict):
            c.error(where, "must be an object like {\"file\": \"thermo.mp4\", \"at\": \"c1\"}")
            continue
        unknown = set(clip) - {"file", "at", "endAt", "place", "from", "x", "y", "w"}
        if unknown:
            c.error(where, f"has unknown keys {sorted(unknown)} (allowed: file, at, endAt, place, from, x, y, w)")
        for key, top in (("x", 1080), ("y", 1920), ("w", 1080)):
            if key in clip and not (str(clip.get("place", "")).startswith("char-") and is_number(clip[key]) and 0 <= clip[key] <= top):
                c.error(f"{where}.{key}", f"must be 0..{top} pixels, on a char-l / char-c / char-r clip")
        if not isinstance(clip.get("file"), str) or not CLIP_FILE.fullmatch(clip["file"]):
            c.error(f"{where}.file", "must be a file name like \"thermo.mp4\" (mp4, webm or mov) in the episode's clips/ folder")
        if clip.get("place", "card") not in CLIP_PLACES:
            c.error(f"{where}.place", f"must be one of {list(CLIP_PLACES)}")
        if "from" in clip and not (is_number(clip["from"]) and clip["from"] >= 0):
            c.error(f"{where}.from", "must be seconds into the clip, 0 or more")


# ---------- AI Dad Hack #8 (ep108, night-feed study): pagestuck, cribside, explain3, quizcard ----------
def check_pagestuck(scene, c):
    """A bold-number hook: an open book stuck on one page with a ribbon, a day counter climbs, z's float off the page."""
    c.text(scene, "line", "", LIMITS["pagestuck.line"])
    c.text(scene, "page", "", LIMITS["pagestuck.page"])
    days = scene.get("days")
    if not (isinstance(days, int) and not isinstance(days, bool) and 1 <= days <= 999):
        c.error("days", "must be a whole number from 1 to 999 (the counter climbs to it)")
    c.text(scene, "daysLabel", "", LIMITS["pagestuck.daysLabel"], required=False)
    c.text(scene, "chip", "", LIMITS["pagestuck.chip"], required=False)
    c.text(scene, "note", "", LIMITS["pagestuck.note"], required=False)


def check_cribside(scene, c):
    """Night by the crib: the baby asleep, dad in an armchair beside her; the phone below: + opens a menu, the photo
    attaches, the prompt types, Send."""
    c.text(scene, "app", "", LIMITS["cribside.app"], required=False)
    _line_items(c, scene, "prompt", LIMITS["cribside.prompt"], LIMITS["cribside.promptLine"])
    c.text(scene, "photo", "", LIMITS["cribside.photo"])
    c.text(scene, "pick", "", LIMITS["cribside.pick"], required=False)
    c.text(scene, "chip", "", LIMITS["cribside.chip"], required=False)
    c.text(scene, "safe", "", LIMITS["cribside.safe"], required=False)


def check_explain3(scene, c):
    """The reply as a lesson: the page photo shrinks into a corner, numbered points light up with a bulb each, a note."""
    c.text(scene, "title", "", LIMITS["explain3.title"], required=False)
    c.text(scene, "page", "", LIMITS["explain3.page"], required=False)
    for i, p in enumerate(c.entries(scene, "points", "", LIMITS["explain3.points"])):
        if not isinstance(p, dict):
            c.error(f"points[{i}]", "must be an object like {\"text\": \"...\", \"at\": \"c0\"}")
            continue
        c.text(p, "text", f"points[{i}].", LIMITS["explain3.text"])
    c.text(scene, "note", "", LIMITS["explain3.note"], required=False)


def check_quizcard(scene, c):
    """A flashcard quiz: each round a question card flips in, the parent's answer types in, an optional follow-up
    ("Why?") bubble, a tick (a cross when "wrong": true); score dots fill; a chip."""
    c.text(scene, "title", "", LIMITS["quizcard.title"], required=False)
    for i, r in enumerate(c.entries(scene, "rounds", "", LIMITS["quizcard.rounds"])):
        if not isinstance(r, dict):
            c.error(f"rounds[{i}]", "must be an object like {\"q\": \"...\", \"a\": \"...\", \"at\": \"c0\"}")
            continue
        c.text(r, "q", f"rounds[{i}].", LIMITS["quizcard.q"])
        c.text(r, "a", f"rounds[{i}].", LIMITS["quizcard.a"])
        c.text(r, "follow", f"rounds[{i}].", LIMITS["quizcard.follow"], required=False)
        if "wrong" in r and not isinstance(r["wrong"], bool):
            c.error(f"rounds[{i}].wrong", "must be true or false")
        c.has_beat(r, "at", f"rounds[{i}].")
    c.text(scene, "chip", "", LIMITS["quizcard.chip"], required=False)


# ---------- AI Dad Hack #9 (ep109, one-loop grocery run): aislewin, listscraps, doormic, aislesort ----------
def check_aislewin(scene, c):
    """Result first: a store floor plan, section blocks; a cart rolls one clean loop through them, each block ticks; a chip."""
    c.text(scene, "line", "", LIMITS["aislewin.line"])
    _line_items(c, scene, "sections", LIMITS["aislewin.sections"], LIMITS["aislewin.section"])
    c.text(scene, "chip", "", LIMITS["aislewin.chip"], required=False)
    c.text(scene, "note", "", LIMITS["aislewin.note"], required=False)


SCRAP_KINDS = ("note", "chat", "receipt")


def check_listscraps(scene, c):
    """The scattered list: scraps (a sticky note, a chat bubble, a receipt back) drop in with their items, a coral
    back-and-forth scribble draws across them with its label, then a chip."""
    for i, sp in enumerate(c.entries(scene, "scraps", "", LIMITS["listscraps.scraps"])):
        if not isinstance(sp, dict):
            c.error(f"scraps[{i}]", "must be an object like {\"from\": \"REF NOTE\", \"items\": [\"Milk\"], \"at\": \"c0\"}")
            continue
        c.text(sp, "from", f"scraps[{i}].", LIMITS["listscraps.from"])
        _line_items(c, sp, "items", LIMITS["listscraps.items"], LIMITS["listscraps.item"])
        if sp.get("kind", SCRAP_KINDS[i % 3]) not in SCRAP_KINDS:
            c.error(f"scraps[{i}].kind", f"must be one of {list(SCRAP_KINDS)}")
    c.text(scene, "back", "", LIMITS["listscraps.back"], required=False)
    c.text(scene, "chip", "", LIMITS["listscraps.chip"], required=False)


def check_doormic(scene, c):
    """Morning dictation by the front door: a door, a hanging bayong, swinging keys, a wall clock; the phone below: the
    mic is tapped, a red rec dot and timer run, the ask (amber) and the dictated lines fill the field, Send."""
    c.text(scene, "app", "", LIMITS["doormic.app"], required=False)
    _line_items(c, scene, "ask", LIMITS["doormic.ask"], LIMITS["doormic.line"])
    _line_items(c, scene, "lines", LIMITS["doormic.lines"], LIMITS["doormic.line"])
    c.text(scene, "time", "", LIMITS["doormic.time"], required=False)
    c.text(scene, "chip", "", LIMITS["doormic.chip"], required=False)
    c.text(scene, "safe", "", LIMITS["doormic.safe"], required=False)


def check_aislesort(scene, c):
    """The reply sorted by section: item tags fly in from a messy heap into their section rows, checkboxes draw, a note."""
    c.text(scene, "title", "", LIMITS["aislesort.title"], required=False)
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["aislesort.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", "must be an object like {\"name\": \"Dairy\", \"items\": [\"Milk\"], \"at\": \"c0\"}")
            continue
        c.text(g, "name", f"groups[{i}].", LIMITS["aislesort.name"])
        _line_items(c, g, "items", LIMITS["aislesort.items"], LIMITS["aislesort.item"])
    c.text(scene, "note", "", LIMITS["aislesort.note"], required=False)


# ---------- AI Dad Hack #10 (ep110, night-shift split): shiftq, bothup, couchmic, shiftbar ----------
LOOKS_MW = ("man", "woman")


def check_shiftq(scene, c):
    """A question to the viewer: a moon clock stuck on 3 AM, the question rises, two parent tiles (a man and a woman), a
    spotlight swings between them, then both light up at once with a tie chip."""
    c.text(scene, "ask", "", LIMITS["shiftq.ask"])
    c.text(scene, "time", "", LIMITS["shiftq.time"], required=False)
    who = scene.get("who")
    if who is not None:
        if not isinstance(who, list) or len(who) != 2:
            c.error("who", "must be two short names, the man first, then the woman")
        else:
            for i, w in enumerate(who):
                if not is_text(w) or len(w) > LIMITS["shiftq.who"]:
                    c.error(f"who[{i}]", f"must be text up to {LIMITS['shiftq.who']} characters")
    c.text(scene, "tie", "", LIMITS["shiftq.tie"], required=False)


def check_bothup(scene, c):
    """Both parents in one bed by the crib: at each cry the crib shakes, a cry bubble pops, both pairs of eyes snap open
    and both heads lift; a clock chip shows the time and a counter climbs; then a chip."""
    _line_items(c, scene, "cries", LIMITS["bothup.cries"], LIMITS["bothup.cry"])
    c.text(scene, "count", "", LIMITS["bothup.count"], required=False)
    c.text(scene, "chip", "", LIMITS["bothup.chip"], required=False)


def check_couchmic(scene, c):
    """Evening dictation on the couch: a living room with a lamp that clicks on, the moon in the window and a wall clock;
    the phone below: the mic is tapped, a rec dot and timer, the ask (amber) and the dictated lines fill the field, Send."""
    c.text(scene, "app", "", LIMITS["couchmic.app"], required=False)
    _line_items(c, scene, "ask", LIMITS["couchmic.ask"], LIMITS["couchmic.line"])
    _line_items(c, scene, "lines", LIMITS["couchmic.lines"], LIMITS["couchmic.line"])
    asks = scene.get("ask") if isinstance(scene.get("ask"), list) else []
    lines = scene.get("lines") if isinstance(scene.get("lines"), list) else []
    if len(asks) + len(lines) > 7:
        c.error("lines", "ask plus lines must be 7 or fewer (the phone holds 7)")
    c.text(scene, "chip", "", LIMITS["couchmic.chip"], required=False)
    c.text(scene, "safe", "", LIMITS["couchmic.safe"], required=False)


def check_shiftbar(scene, c):
    """The reply as a night timeline: two lanes (a man and a woman), on-duty blocks grow along the hours while the other
    lane sleeps, a handoff pin drops at each change, then up to three plain lines of the plan and a note."""
    c.text(scene, "title", "", LIMITS["shiftbar.title"], required=False)
    start, hours = scene.get("startHour", 21), scene.get("hours", 10)
    if not isinstance(start, int) or isinstance(start, bool) or not 0 <= start <= 23:
        c.error("startHour", "must be the first hour, 0 to 23 (21 = 9 PM)")
    low, high = LIMITS["shiftbar.hours"]
    if not isinstance(hours, int) or isinstance(hours, bool) or not low <= hours <= high:
        c.error("hours", f"must be a whole number of hours, {low} to {high}")
        hours = high
    people = scene.get("people")
    if not isinstance(people, list) or len(people) != 2:
        c.error("people", 'must be two of {"name": "Ako", "look": "man"}')
    else:
        for i, p in enumerate(people):
            if not isinstance(p, dict):
                c.error(f"people[{i}]", 'must be an object like {"name": "Ako", "look": "man"}')
                continue
            c.text(p, "name", f"people[{i}].", LIMITS["shiftbar.name"])
            if p.get("look") not in LOOKS_MW:
                c.error(f"people[{i}].look", f"must be one of {list(LOOKS_MW)} (draw every person as who they are)")
    for i, s in enumerate(c.entries(scene, "shifts", "", LIMITS["shiftbar.shifts"])):
        if not isinstance(s, dict):
            c.error(f"shifts[{i}]", 'must be an object like {"who": 0, "from": 0, "to": 5, "at": "c0"}')
            continue
        if s.get("who") not in (0, 1):
            c.error(f"shifts[{i}].who", "must be 0 or 1 (the person on duty)")
        a, b = s.get("from"), s.get("to")
        if not (is_number(a) and is_number(b) and 0 <= a < b <= hours):
            c.error(f"shifts[{i}]", f"from and to must be hours from the start, 0 <= from < to <= {hours}")
        c.text(s, "label", f"shifts[{i}].", LIMITS["shiftbar.label"], required=False)
    c.text(scene, "handoff", "", LIMITS["shiftbar.handoff"], required=False)
    if "lines" in scene:
        _line_items(c, scene, "lines", LIMITS["shiftbar.lines"], LIMITS["shiftbar.line"])
    c.text(scene, "note", "", LIMITS["shiftbar.note"], required=False)


# ---------- AI Dad Hack #11 (ep111, Remote Control from the pedia's waiting room): phonepeek, qrbeam, approvetap, laptopawake ----------
def check_phonepeek(scene, c):
    """A "watch this" cold open: a waiting room (chairs, a wall clock, a now-serving board that flips), a place chip and a
    wait chip; a phone in hand shows a Code session whose activity lines scroll in under a blinking cursor; then a chip."""
    c.text(scene, "place", "", LIMITS["phonepeek.place"], required=False)
    c.text(scene, "wait", "", LIMITS["phonepeek.wait"], required=False)
    c.text(scene, "session", "", LIMITS["phonepeek.session"], required=False)
    _line_items(c, scene, "lines", LIMITS["phonepeek.lines"], LIMITS["phonepeek.line"])
    c.text(scene, "chip", "", LIMITS["phonepeek.chip"], required=False)


def check_qrbeam(scene, c):
    """A laptop at home: the command types into its terminal, the space key presses, a QR code pops on the screen, a phone
    beside it scans it (a beam sweeps across) and shows the session as connected; then a chip."""
    c.text(scene, "command", "", LIMITS["qrbeam.command"])
    c.text(scene, "hint", "", LIMITS["qrbeam.hint"], required=False)
    c.text(scene, "session", "", LIMITS["qrbeam.session"], required=False)
    c.text(scene, "chip", "", LIMITS["qrbeam.chip"], required=False)


def check_approvetap(scene, c):
    """The phone in the Code tab: the dad's message, a permission card with two buttons, a thumb taps the second one
    (allow), the card turns into a tick, progress steps tick in, then a screenshot attaches in the composer and Send."""
    c.text(scene, "session", "", LIMITS["approvetap.session"], required=False)
    c.text(scene, "msg", "", LIMITS["approvetap.msg"], required=False)
    c.text(scene, "ask", "", LIMITS["approvetap.ask"])
    for key in ("allow", "deny"):
        c.text(scene, key, "", LIMITS["approvetap.button"], required=False)
    if "steps" in scene:
        _line_items(c, scene, "steps", LIMITS["approvetap.steps"], LIMITS["approvetap.step"])
    c.text(scene, "attach", "", LIMITS["approvetap.attach"], required=False)


def check_laptopawake(scene, c):
    """The catch: a house with the laptop on the table, plugged in, its screen glowing with the running session, a sticky
    slaps on; dots travel between it and a phone outside (the window); rule rows tick in; then a plan chip."""
    c.text(scene, "sticky", "", LIMITS["laptopawake.sticky"], required=False)
    c.text(scene, "screen", "", LIMITS["laptopawake.screen"], required=False)
    c.text(scene, "phone", "", LIMITS["laptopawake.phone"], required=False)
    _line_items(c, scene, "rules", LIMITS["laptopawake.rules"], LIMITS["laptopawake.rule"])
    c.text(scene, "plan", "", LIMITS["laptopawake.plan"], required=False)


# ---------- AI Dad Hack #12 (ep112, price per piece before the 12.12 sale): packmyth, cartnight, shotpick, unitrank ----------
def check_packmyth(scene, c):
    """A myth hook: the question rises, a small and a big doodle diaper pack drop in (the big one with a starburst tag),
    a balance beam under them tips toward the big one, then a coral stamp slams across it (stampAt) and a chip."""
    c.text(scene, "ask", "", LIMITS["packmyth.ask"])
    packs = scene.get("packs")
    if not isinstance(packs, list) or len(packs) != 2:
        c.error("packs", "must be two short labels, the small pack first, then the big one")
    else:
        for i, p in enumerate(packs):
            if not is_text(p) or len(p) > LIMITS["packmyth.pack"]:
                c.error(f"packs[{i}]", f"must be text up to {LIMITS['packmyth.pack']} characters")
    c.text(scene, "tag", "", LIMITS["packmyth.tag"], required=False)
    c.text(scene, "stamp", "", LIMITS["packmyth.stamp"], required=False)
    c.text(scene, "chip", "", LIMITS["packmyth.chip"], required=False)


def check_cartnight(scene, c):
    """The cart the night before a sale: a night strip with a countdown badge whose colon blinks; a phone shop cart where
    item rows (a pack doodle, name, pieces, price) slide in; at snapAt a screenshot flash and a saved toast; a chip."""
    c.text(scene, "badge", "", LIMITS["cartnight.badge"], required=False)
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["cartnight.items"])):
        if not isinstance(it, dict):
            c.error(f"items[{i}]", 'must be an object like {"name": "Diapers", "pcs": "40 pcs", "price": "₱599", "at": "c1"}')
            continue
        c.text(it, "name", f"items[{i}].", LIMITS["cartnight.name"])
        c.text(it, "pcs", f"items[{i}].", LIMITS["cartnight.pcs"])
        c.text(it, "price", f"items[{i}].", LIMITS["cartnight.price"])
    c.text(scene, "chip", "", LIMITS["cartnight.chip"], required=False)


def check_shotpick(scene, c):
    """The Claude app: + is tapped (plusAt), a sheet offers Camera / Photos / Files, Photos is picked (pickAt), a photo
    grid opens and the screenshot gets a check, it flies into the composer as a file chip (attachAt), the prompt lines
    type in, Send (sendAt) lifts it into a sent bubble; a chip."""
    c.text(scene, "file", "", LIMITS["shotpick.file"], required=False)
    _line_items(c, scene, "prompt", LIMITS["shotpick.prompt"], LIMITS["shotpick.line"])
    c.text(scene, "chip", "", LIMITS["shotpick.chip"], required=False)


def check_unitrank(scene, c):
    """The reply as a price-per-piece race: rows (name, the math, the price per piece) slide in, each with a bar whose
    length follows its value; at bestAt the cheapest row turns green with a trophy and its best label; a row may carry a
    coral tag; a note chip."""
    c.text(scene, "title", "", LIMITS["unitrank.title"], required=False)
    rows = c.entries(scene, "rows", "", LIMITS["unitrank.rows"])
    for i, r in enumerate(rows):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"name": "64 pcs", "math": "₱999 ÷ 64", "per": "₱15.61", "value": 15.61}')
            continue
        c.text(r, "name", f"rows[{i}].", LIMITS["unitrank.name"])
        c.text(r, "math", f"rows[{i}].", LIMITS["unitrank.math"], required=False)
        c.text(r, "per", f"rows[{i}].", LIMITS["unitrank.per"])
        if not (is_number(r.get("value")) and r["value"] > 0):
            c.error(f"rows[{i}].value", "must be a positive number (the bar length follows it)")
        c.text(r, "tag", f"rows[{i}].", LIMITS["unitrank.tag"], required=False)
    best = scene.get("bestRow")
    if best is not None and not (isinstance(best, int) and not isinstance(best, bool) and 0 <= best < len(rows)):
        c.error("bestRow", "must be the index of the cheapest row")
    c.text(scene, "best", "", LIMITS["unitrank.best"], required=False)
    c.text(scene, "note", "", LIMITS["unitrank.note"], required=False)


# ---------- AI Dad Hack #13 (ep113, Claude Duet messages first): nightfeed, watchloop, firstping, okfirst ----------
PING_KINDS = ("clash", "invoice", "reply")


def check_nightfeed(scene, c):
    """A POV hook at night: the POV line rises; a dark room card with a window (moon, twinkling stars), a wall clock
    whose second hand ticks, a dad's arm rocking a swaddled baby girl, a phone face-down on a side table with a muted
    tag; at chipAt a small cloud in the window glows with a pulsing ring and a chip pops."""
    c.text(scene, "pov", "", LIMITS["nightfeed.pov"])
    c.text(scene, "time", "", LIMITS["nightfeed.time"], required=False)
    c.text(scene, "phone", "", LIMITS["nightfeed.phone"], required=False)
    c.text(scene, "chip", "", LIMITS["nightfeed.chip"], required=False)


def check_watchloop(scene, c):
    """Handing the watch to an agent: a message card from Papa types the instruction line by line; below, a doodle
    cloud computer with a sweeping ring, app word-cards wired to it with dots running along the wires, and a phone and
    a laptop that go dark (offAt) while the cloud keeps turning; an "every" label under the cloud."""
    c.text(scene, "title", "", LIMITS["watchloop.title"], required=False)
    _line_items(c, scene, "prompt", LIMITS["watchloop.prompt"], LIMITS["watchloop.line"])
    apps = c.entries(scene, "apps", "", LIMITS["watchloop.apps"])
    for i, a in enumerate(apps):
        if not is_text(a) or len(a) > LIMITS["watchloop.app"]:
            c.error(f"apps[{i}]", f"must be text up to {LIMITS['watchloop.app']} characters")
    c.text(scene, "every", "", LIMITS["watchloop.every"], required=False)
    c.text(scene, "off", "", LIMITS["watchloop.off"], required=False)


def check_firstping(scene, c):
    """The agent messages first: a sunrise strip; a phone lock screen where a notification banner drops (pingAt) and
    grows into a brief card whose rows pop in, each with a colored kind (clash coral, invoice amber, reply teal)."""
    c.text(scene, "sky", "", LIMITS["firstping.sky"], required=False)
    c.text(scene, "from", "", LIMITS["firstping.from"], required=False)
    c.text(scene, "banner", "", LIMITS["firstping.banner"])
    c.text(scene, "title", "", LIMITS["firstping.title"], required=False)
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["firstping.items"])):
        if not isinstance(it, dict):
            c.error(f"items[{i}]", 'must be an object like {"kind": "clash", "icon": "📅", "text": "2 meetings at 10 AM", "at": "c1"}')
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["firstping.item"])
        if it.get("kind") not in PING_KINDS:
            c.error(f"items[{i}].kind", f"must be one of {', '.join(PING_KINDS)}")
        c.text(it, "icon", f"items[{i}].", 4, required=False)


def check_okfirst(scene, c):
    """Approve before send: a draft email card (to, subject, body lines) under a "waiting for you" tag; an approval bar
    with Edit and Approve; at editAt one word in the body is struck and its new word writes in; at approveAt Approve is
    tapped, the card slides out under a SENT stamp; then a plan chip and a usage meter that ticks up a notch at a time."""
    c.text(scene, "tag", "", LIMITS["okfirst.tag"], required=False)
    c.text(scene, "to", "", LIMITS["okfirst.to"], required=False)
    c.text(scene, "subject", "", LIMITS["okfirst.subject"])
    lines = scene.get("lines")
    _line_items(c, scene, "lines", LIMITS["okfirst.lines"], LIMITS["okfirst.line"])
    edit = scene.get("edit")
    if edit is not None:
        if not isinstance(edit, dict):
            c.error("edit", 'must be an object like {"from": "ASAP", "to": "this week"}')
        else:
            c.text(edit, "from", "edit.", LIMITS["okfirst.word"])
            c.text(edit, "to", "edit.", LIMITS["okfirst.word"])
            body = " ".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in (lines or []))
            if is_text(edit.get("from")) and edit["from"] not in body.split():
                c.error("edit.from", "must be a whole word of one of the lines")
    c.text(scene, "ask", "", LIMITS["okfirst.ask"], required=False)
    c.text(scene, "stamp", "", LIMITS["okfirst.stamp"], required=False)
    c.text(scene, "plan", "", LIMITS["okfirst.plan"], required=False)
    c.text(scene, "meter", "", LIMITS["okfirst.meter"], required=False)


# ---------- AI Dad Hack #14 (ep114, Claude Code cloud session with the laptop shut): lidshut, repopick, strollerwalk, branchcard ----------
def check_lidshut(scene, c):
    """A bold-claim hook: the claim rises word by word; a doodle laptop shows a few code lines, then its lid slams shut
    (shutAt) and it rests with z's; above it a cloud with two gears keeps turning and a "still coding" stamp slams on
    (stampAt); an optional chip pops (chipAt)."""
    c.text(scene, "claim", "", LIMITS["lidshut.claim"])
    if "lines" in scene:
        _line_items(c, scene, "lines", LIMITS["lidshut.lines"], LIMITS["lidshut.line"])
    c.text(scene, "stamp", "", LIMITS["lidshut.stamp"], required=False)
    c.text(scene, "chip", "", LIMITS["lidshut.chip"], required=False)


def check_repopick(scene, c):
    """Starting a cloud task one-handed: a phone on the Code tab; a repository list drops in and one row is picked
    (pickAt, the row with "pick": true), a branch chip; the task types into the composer line by line, a mode chip, and
    Send is tapped (sendAt); a baby's hand holds the other side of the phone frame; optional chip (chipAt)."""
    c.text(scene, "title", "", LIMITS["repopick.title"], required=False)
    repos = c.entries(scene, "repos", "", LIMITS["repopick.repos"])
    picked = 0
    for i, r in enumerate(repos):
        name = r.get("name") if isinstance(r, dict) else r
        if not is_text(name) or len(name) > LIMITS["repopick.repo"]:
            c.error(f"repos[{i}]", f"must be text up to {LIMITS['repopick.repo']} characters (or {{\"name\": ..., \"pick\": true}})")
        if isinstance(r, dict) and r.get("pick"):
            picked += 1
    if repos and picked != 1:
        c.error("repos", 'mark exactly one repository with "pick": true')
    c.text(scene, "branch", "", LIMITS["repopick.branch"], required=False)
    _line_items(c, scene, "prompt", LIMITS["repopick.prompt"], LIMITS["repopick.line"])
    c.text(scene, "mode", "", LIMITS["repopick.mode"], required=False)
    c.text(scene, "sent", "", LIMITS["repopick.sent"], required=False)
    c.text(scene, "chip", "", LIMITS["repopick.chip"], required=False)


def check_strollerwalk(scene, c):
    """The walk while it runs: a morning street; a dad's arm pushes a stroller (a baby girl with a bow peeks out) that
    rolls in place while the street scrolls; the phone pokes out of a pocket; above, a cloud VM with turning gears and a
    step list that ticks one by one; a small house with the laptop shut and z's; optional sky label and chip (chipAt)."""
    c.text(scene, "sky", "", LIMITS["strollerwalk.sky"], required=False)
    _line_items(c, scene, "steps", LIMITS["strollerwalk.steps"], LIMITS["strollerwalk.step"])
    c.text(scene, "home", "", LIMITS["strollerwalk.home"], required=False)
    c.text(scene, "chip", "", LIMITS["strollerwalk.chip"], required=False)


def check_branchcard(scene, c):
    """Back at the desk: a browser card with the pushed branch, a Changes card whose +/- counts pop in, diff lines
    (green "+", red "-") slide in, a Create PR button is tapped (tapAt) and a "done" chip pops; then 1 to 3
    chips (plan, requirement, usage) drop in under the card, the first one amber."""
    c.text(scene, "title", "", LIMITS["branchcard.title"], required=False)
    c.text(scene, "branch", "", LIMITS["branchcard.branch"])
    for i, d in enumerate(c.entries(scene, "diff", "", LIMITS["branchcard.diff"])):
        text = d.get("text") if isinstance(d, dict) else d
        if not is_text(text) or len(text) > LIMITS["branchcard.line"] or text[0] not in "+-":
            c.error(f"diff[{i}]", f"must be text up to {LIMITS['branchcard.line']} characters starting with + or - (or {{\"text\", \"at\"}})")
    for key in ("added", "removed"):
        v = scene.get(key)
        if v is not None and (not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 9999):
            c.error(key, "must be a whole number from 0 to 9999")
    c.text(scene, "button", "", LIMITS["branchcard.button"], required=False)
    c.text(scene, "done", "", LIMITS["branchcard.done"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["branchcard.chips"], LIMITS["branchcard.chip"])


# ---------- AI Dad Hack #15 (ep115, a one-page sheet for Lola): fridgenote, lolabuzz, walkmic, sitsheet ----------
def check_fridgenote(scene, c):
    """Result first: the headline rises word by word; a doodle fridge, a paper sheet slides onto its door and a magnet
    thumps it in place; the sheet's title and 2 to 4 heading rows write in with ticks; a stamp slams on (stampAt); an
    optional chip pops (chipAt)."""
    c.text(scene, "headline", "", LIMITS["fridgenote.headline"])
    c.text(scene, "title", "", LIMITS["fridgenote.title"], required=False)
    _line_items(c, scene, "rows", LIMITS["fridgenote.rows"], LIMITS["fridgenote.row"])
    c.text(scene, "stamp", "", LIMITS["fridgenote.stamp"], required=False)
    c.text(scene, "chip", "", LIMITS["fridgenote.chip"], required=False)


def check_lolabuzz(scene, c):
    """The last time: a dad at his laptop in a meeting (a "where" badge); beside him a phone where the grandma calls
    (a woman with grey hair in a bun); each message bubble drops in with a buzz; a missed-call badge counts up to
    `missed` (missedAt); an optional chip (chipAt)."""
    c.text(scene, "name", "", LIMITS["lolabuzz.name"], required=False)
    c.text(scene, "where", "", LIMITS["lolabuzz.where"], required=False)
    _line_items(c, scene, "msgs", LIMITS["lolabuzz.msgs"], LIMITS["lolabuzz.msg"])
    m = scene.get("missed")
    if m is not None and (not isinstance(m, int) or isinstance(m, bool) or not 1 <= m <= 9):
        c.error("missed", "must be a whole number from 1 to 9")
    c.text(scene, "chip", "", LIMITS["lolabuzz.chip"], required=False)


def check_walkmic(scene, c):
    """Dictation on a walk through the house: 2 to 4 spot cards (icon and name) across the top light up at their beat;
    a phone below: the mic is tapped (micAt) and pulses, a rec timer runs, the ask (amber) and the lines fill the
    field, Send (sendAt); optional time chip and a safe note (safeAt)."""
    c.text(scene, "chip", "", LIMITS["walkmic.chip"], required=False)
    c.text(scene, "app", "", LIMITS["walkmic.app"], required=False)
    for i, sp in enumerate(c.entries(scene, "spots", "", LIMITS["walkmic.spots"])):
        if not isinstance(sp, dict):
            c.error(f"spots[{i}]", 'must be an object like {"icon": "🗄️", "name": "Blue drawer", "at": "c2"}')
            continue
        c.text(sp, "icon", f"spots[{i}].", 4)
        c.text(sp, "name", f"spots[{i}].", LIMITS["walkmic.name"])
    _line_items(c, scene, "ask", LIMITS["walkmic.ask"], LIMITS["walkmic.line"])
    if "lines" in scene:
        _line_items(c, scene, "lines", LIMITS["walkmic.lines"], LIMITS["walkmic.line"])
    c.text(scene, "safe", "", LIMITS["walkmic.safe"], required=False)


def check_sitsheet(scene, c):
    """The reply as a one-page sheet: a paper card with a title; 2 or 3 sections (icon and heading) drop in at their
    beat and their rows write in with ticks; a note chip (noteAt); then a screenshot flash and a shot chip (shotAt)."""
    c.text(scene, "tag", "", LIMITS["sitsheet.tag"], required=False)
    c.text(scene, "title", "", LIMITS["sitsheet.title"])
    for i, sec in enumerate(c.entries(scene, "sections", "", LIMITS["sitsheet.sections"])):
        if not isinstance(sec, dict):
            c.error(f"sections[{i}]", 'must be an object like {"icon": "📍", "head": "Where things are", "rows": ["..."], "at": "c0"}')
            continue
        c.text(sec, "head", f"sections[{i}].", LIMITS["sitsheet.head"])
        c.text(sec, "icon", f"sections[{i}].", 4, required=False)
        rows = sec.get("rows")
        if not isinstance(rows, list) or not LIMITS["sitsheet.rows"][0] <= len(rows) <= LIMITS["sitsheet.rows"][1]:
            c.error(f"sections[{i}].rows", "must be a list of 1 to 3 entries")
        else:
            for k, r in enumerate(rows):
                if not is_text(r) or len(r) > LIMITS["sitsheet.row"]:
                    c.error(f"sections[{i}].rows[{k}]", f"must be text up to {LIMITS['sitsheet.row']} characters")
    c.text(scene, "note", "", LIMITS["sitsheet.note"], required=False)
    c.text(scene, "shot", "", LIMITS["sitsheet.shot"], required=False)


# ---------- AI Dad Hack #16 (ep116, ElevenLabs voices Claude's script): whovoice, napdesk, connplug, scriptvoice, hopcut ----------
def check_whovoice(scene, c):
    """A question to the viewer: the question rises word by word and its "?" wobbles; an audio card plays (a playhead
    sweeps over waveform bars, a timer runs); an answer stamp slams on the card (answerAt); 1 or 2 chips pop under it."""
    c.text(scene, "ask", "", LIMITS["whovoice.ask"])
    c.text(scene, "file", "", LIMITS["whovoice.file"], required=False)
    c.text(scene, "len", "", LIMITS["whovoice.len"], required=False)
    c.text(scene, "answer", "", LIMITS["whovoice.answer"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["whovoice.chips"], LIMITS["whovoice.chip"])


def check_napdesk(scene, c):
    """The catch: a desk with a laptop whose screen shows the task, a crib beside it where the baby girl (a bow) sleeps
    with floating z's, a wall clock chip and a due chip; at micAt a mic pops up and gets a red slash and a "shh";
    optional chip (chipAt)."""
    c.text(scene, "time", "", LIMITS["napdesk.time"], required=False)
    c.text(scene, "task", "", LIMITS["napdesk.task"])
    c.text(scene, "due", "", LIMITS["napdesk.due"], required=False)
    c.text(scene, "name", "", LIMITS["napdesk.name"], required=False)
    c.text(scene, "chip", "", LIMITS["napdesk.chip"], required=False)


def check_connplug(scene, c):
    """Connect once: a Connectors card, the search types in, 2 to 4 rows drop in and the row with "pick": true lights
    up (pickAt), its button is tapped; a sign-in pill; then a plug row: a Claude block and the picked tool, the cable's
    plug flies in and snaps (plugAt), a done chip; 0 to 2 chips under it."""
    c.text(scene, "title", "", LIMITS["connplug.title"], required=False)
    c.text(scene, "search", "", LIMITS["connplug.search"], required=False)
    rows = c.entries(scene, "rows", "", LIMITS["connplug.rows"])
    picked = 0
    for i, r in enumerate(rows):
        name = r.get("name") if isinstance(r, dict) else r
        if not is_text(name) or len(name) > LIMITS["connplug.row"]:
            c.error(f"rows[{i}]", f"must be text up to {LIMITS['connplug.row']} characters (or {{\"name\": ..., \"pick\": true}})")
        if isinstance(r, dict) and r.get("pick"):
            picked += 1
    if rows and picked != 1:
        c.error("rows", 'mark exactly one row with "pick": true')
    c.text(scene, "button", "", LIMITS["connplug.button"], required=False)
    c.text(scene, "signin", "", LIMITS["connplug.signin"], required=False)
    c.text(scene, "from", "", LIMITS["connplug.from"], required=False)
    c.text(scene, "done", "", LIMITS["connplug.done"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["connplug.chips"], LIMITS["connplug.chip"])


def check_scriptvoice(scene, c):
    """One chat, script and voice: a chat card; a connector toggle switches on (toggleAt); the prompt types into a user
    bubble line by line; Claude's script lines write in as a quote; a tool card runs, its waveform bars grow (toolAt);
    a link card pops (linkAt)."""
    c.text(scene, "toggle", "", LIMITS["scriptvoice.toggle"], required=False)
    _line_items(c, scene, "prompt", LIMITS["scriptvoice.prompt"], LIMITS["scriptvoice.line"])
    _line_items(c, scene, "script", LIMITS["scriptvoice.script"], LIMITS["scriptvoice.line"])
    c.text(scene, "tool", "", LIMITS["scriptvoice.tool"], required=False)
    c.text(scene, "link", "", LIMITS["scriptvoice.link"], required=False)


def check_hopcut(scene, c):
    """Old way vs one chat: 2 to 5 step chips hop in along a zigzag of arrows; at cutAt a red marker strikes them out;
    the new way pops as one big card with a single arrow (newAt); 0 to 3 note chips pop under it."""
    c.text(scene, "title", "", LIMITS["hopcut.title"], required=False)
    _line_items(c, scene, "old", LIMITS["hopcut.old"], LIMITS["hopcut.step"])
    c.text(scene, "new", "", LIMITS["hopcut.new"])
    if "notes" in scene:
        _line_items(c, scene, "notes", LIMITS["hopcut.notes"], LIMITS["hopcut.note"])


# ---------- AI Dad Hack #17 (ep117, calm the 11 PM text): hotdraft, sinkstack, pastecalm, tonedial ----------
def check_hotdraft(scene, c):
    """Watch this, cold open: the headline rises word by word; a phone message thread to `to` with an optional earlier incoming bubble (`last`); the snappy draft (1 to 3
    lines, coral) types into the field, a thumb hovers over send; a WAIT stamp slams on (stampAt); a time chip (chipAt)."""
    c.text(scene, "headline", "", LIMITS["hotdraft.headline"])
    c.text(scene, "to", "", LIMITS["hotdraft.to"], required=False)
    c.text(scene, "last", "", LIMITS["hotdraft.last"], required=False)
    _line_items(c, scene, "draft", LIMITS["hotdraft.draft"], LIMITS["hotdraft.line"])
    c.text(scene, "stamp", "", LIMITS["hotdraft.stamp"], required=False)
    c.text(scene, "chip", "", LIMITS["hotdraft.chip"], required=False)


def check_sinkstack(scene, c):
    """The problem: a doodle sink where baby bottles drop in one by one (2 to 8, a counter follows), a wall clock shows
    `clock`; 1 or 2 tired meters (name, level 5 to 60 percent) drain at meterAt; an optional chip (chipAt)."""
    c.text(scene, "title", "", LIMITS["sinkstack.title"], required=False)
    b = scene.get("bottles")
    if not isinstance(b, int) or isinstance(b, bool) or not 2 <= b <= 8:
        c.error("bottles", "must be a whole number from 2 to 8")
    c.text(scene, "clock", "", LIMITS["sinkstack.clock"], required=False)
    if "meters" in scene:
        for i, m in enumerate(c.entries(scene, "meters", "", LIMITS["sinkstack.meters"])):
            if not isinstance(m, dict):
                c.error(f"meters[{i}]", 'must be an object like {"name": "Papa", "level": 15}')
                continue
            c.text(m, "name", f"meters[{i}].", LIMITS["sinkstack.name"])
            lv = m.get("level")
            if not isinstance(lv, int) or isinstance(lv, bool) or not 5 <= lv <= 60:
                c.error(f"meters[{i}].level", "must be a whole number from 5 to 60")
    c.text(scene, "chip", "", LIMITS["sinkstack.chip"], required=False)


def check_pastecalm(scene, c):
    """The hack: 2 or 3 step chips light up across the top; a phone below: the ask (amber) types into the field, then
    the pasted draft drops in as a coral quote block with a "Pasted" tag (pasteAt), Send (sendAt); a note card (noteAt)."""
    c.text(scene, "app", "", LIMITS["pastecalm.app"], required=False)
    if "steps" in scene:
        _line_items(c, scene, "steps", LIMITS["pastecalm.steps"], LIMITS["pastecalm.step"])
    _line_items(c, scene, "ask", LIMITS["pastecalm.ask"], LIMITS["pastecalm.line"])
    _line_items(c, scene, "paste", LIMITS["pastecalm.paste"], LIMITS["pastecalm.line"])
    c.text(scene, "note", "", LIMITS["pastecalm.note"], required=False)


def check_tonedial(scene, c):
    """The reply: the old draft shrinks to a grey bubble and is struck out; a tone dial's needle swings from hot to calm
    (dialAt); the calm message (2 to 4 lines, teal bubble) writes in line by line; a note chip (noteAt); the partner's
    reply bubble pops in with a heart (replyAt)."""
    c.text(scene, "tag", "", LIMITS["tonedial.tag"], required=False)
    c.text(scene, "before", "", LIMITS["tonedial.before"])
    c.text(scene, "to", "", LIMITS["tonedial.to"], required=False)
    _line_items(c, scene, "after", LIMITS["tonedial.after"], LIMITS["tonedial.line"])
    c.text(scene, "note", "", LIMITS["tonedial.note"], required=False)
    c.text(scene, "reply", "", LIMITS["tonedial.reply"], required=False)


# ---------- AI Dad Hack #17 (ep117, newborn paperwork run): deskpile, micplan, searchtabs, datetrail, qflip ----------
def check_deskpile(scene, c):
    """Bold-claim hook: the headline rises word by word; 2 to 4 folders (icon + name tab) drop onto a growing stack at
    their beats; a calendar badge counts down from `days` to `daysTo` (whole numbers, 1 to 60) and its ring turns
    coral; an optional amber chip (chipAt)."""
    c.text(scene, "headline", "", LIMITS["deskpile.headline"])
    _icon_items(c, scene, "folders", LIMITS["deskpile.folders"], "name", LIMITS["deskpile.name"], LIMITS["deskpile.icon"])
    for k in ("days", "daysTo"):
        if k in scene:
            v = scene[k]
            if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 60:
                c.error(k, "must be a whole number from 1 to 60")
    c.text(scene, "unit", "", LIMITS["deskpile.unit"], required=False)
    c.text(scene, "chip", "", LIMITS["deskpile.chip"], required=False)


def check_micplan(scene, c):
    """The hack by voice: a phone whose mic button pulses with rings while a waveform dances; the dictated lines (2 to
    10, English) write into the field at their beats; at sendAt the mic becomes the send arrow and is tapped; a note
    card right of the phone (noteAt)."""
    c.text(scene, "app", "", LIMITS["micplan.app"], required=False)
    _line_items(c, scene, "lines", LIMITS["micplan.lines"], LIMITS["micplan.line"])
    c.text(scene, "note", "", LIMITS["micplan.note"], required=False)


def check_searchtabs(scene, c):
    """Web search with sources: a search bar types the query; a magnifier glides down over 2 to 4 site cards (domain)
    and each gets a check stamp and a numbered citation bubble at its beat; an optional note chip (noteAt)."""
    c.text(scene, "tag", "", LIMITS["searchtabs.tag"], required=False)
    c.text(scene, "query", "", LIMITS["searchtabs.query"], required=False)
    _line_items(c, scene, "sites", LIMITS["searchtabs.sites"], LIMITS["searchtabs.site"])
    c.text(scene, "note", "", LIMITS["searchtabs.note"], required=False)


def check_datetrail(scene, c):
    """The plan as a trail: a dotted path runs down the left, a heart marker hops to each of 2 to 4 stops (time badge +
    text card) at their beats; an optional note chip (noteAt)."""
    c.text(scene, "tag", "", LIMITS["datetrail.tag"], required=False)
    for i, st in enumerate(c.entries(scene, "stops", "", LIMITS["datetrail.stops"])):
        if not isinstance(st, dict):
            c.error(f"stops[{i}]", 'must be an object like {"time": "9:05", "text": "Mango + crackers", "at": "c0"}')
            continue
        c.text(st, "time", f"stops[{i}].", LIMITS["datetrail.time"])
        c.text(st, "text", f"stops[{i}].", LIMITS["datetrail.text"])
    c.text(scene, "note", "", LIMITS["datetrail.note"], required=False)


def check_qflip(scene, c):
    """Question cards: 2 or 3 cards flip from a "?" back to their question at their beats; the card at `pick` (index)
    gets a glow and a heart at pickAt; an optional note chip (noteAt)."""
    c.text(scene, "title", "", LIMITS["qflip.title"], required=False)
    cards = scene.get("cards")
    _line_items(c, scene, "cards", LIMITS["qflip.cards"], LIMITS["qflip.card"])
    if "pick" in scene:
        pk = scene["pick"]
        if not isinstance(pk, int) or isinstance(pk, bool) or not isinstance(cards, list) or not 0 <= pk < len(cards):
            c.error("pick", "must be the index of one of the cards")
    c.text(scene, "note", "", LIMITS["qflip.note"], required=False)


# ---------- AI Dad Hack #18 (ep118, Spotify connector focus playlist): vibelist, shnscroll, cablelink, vibeprompt, finetags ----------
def check_vibelist(scene, c):
    """Result-first hook: a playlist card (cover with a spinning record, title, sub line) whose 2 to 5 track rows drop
    in; the top row plays (equalizer bars); a stamp slams on (stampAt); 0 to 2 chips pop under the card."""
    c.text(scene, "title", "", LIMITS["vibelist.title"])
    c.text(scene, "sub", "", LIMITS["vibelist.sub"], required=False)
    _line_items(c, scene, "rows", LIMITS["vibelist.rows"], LIMITS["vibelist.row"])
    c.text(scene, "stamp", "", LIMITS["vibelist.stamp"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["vibelist.chips"], LIMITS["vibelist.chip"])


def check_shnscroll(scene, c):
    """The old way: a time chip and a task chip; a phone whose grid of 3 to 8 playlist tiles scrolls up and loops while
    a thumb swipes; the scroll speeds up; an amber chip (chipAt)."""
    c.text(scene, "time", "", LIMITS["shnscroll.time"], required=False)
    c.text(scene, "task", "", LIMITS["shnscroll.task"], required=False)
    _line_items(c, scene, "tiles", LIMITS["shnscroll.tiles"], LIMITS["shnscroll.tile"])
    c.text(scene, "chip", "", LIMITS["shnscroll.chip"], required=False)


def check_cablelink(scene, c):
    """Connect once: 2 to 4 numbered steps tick in at their beats; two round nodes (from, to) and at linkAt a cable
    draws between them with a pulse running along it and a done badge; 0 to 2 chips pop below."""
    _line_items(c, scene, "steps", LIMITS["cablelink.steps"], LIMITS["cablelink.step"])
    c.text(scene, "from", "", LIMITS["cablelink.from"], required=False)
    c.text(scene, "to", "", LIMITS["cablelink.to"], required=False)
    c.text(scene, "done", "", LIMITS["cablelink.done"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["cablelink.chips"], LIMITS["cablelink.chip"])


def check_vibeprompt(scene, c):
    """The one message: a chat card; a connector pill switches on (toggleAt); the prompt (1 to 6 lines) types into the
    user bubble; 0 to 3 vibe sliders (label, value) slide to their spot; a tool card with a spinning disc (toolAt); an
    open button pops and is tapped (openAt)."""
    c.text(scene, "toggle", "", LIMITS["vibeprompt.toggle"], required=False)
    _line_items(c, scene, "prompt", LIMITS["vibeprompt.prompt"], LIMITS["vibeprompt.line"])
    if "knobs" in scene:
        for i, k in enumerate(c.entries(scene, "knobs", "", LIMITS["vibeprompt.knobs"])):
            if not isinstance(k, dict):
                c.error(f"knobs[{i}]", 'must be an object like {"label": "Lyrics", "value": "none"}')
                continue
            c.text(k, "label", f"knobs[{i}].", LIMITS["vibeprompt.label"])
            c.text(k, "value", f"knobs[{i}].", LIMITS["vibeprompt.value"])
    c.text(scene, "tool", "", LIMITS["vibeprompt.tool"], required=False)
    c.text(scene, "open", "", LIMITS["vibeprompt.open"], required=False)


def check_finetags(scene, c):
    """The catch: 2 to 4 hanging tags swing in on strings from a rail at their beats, the first one coral; an optional
    amber note chip (noteAt)."""
    c.text(scene, "title", "", LIMITS["finetags.title"], required=False)
    _line_items(c, scene, "tags", LIMITS["finetags.tags"], LIMITS["finetags.tag"])
    c.text(scene, "note", "", LIMITS["finetags.note"], required=False)


# ---------- Dad Lesson #7 (ep207, tummy time): minutedial, matcry, musclemap, tummyclock, trickgrid, awakerule, headcheck, matrefs, chesthug ----------
MUSCLE_PARTS = ("neck", "shoulder", "arm")
TRICK_ICONS = ("chest", "towel", "toy", "diaper")


def check_minutedial(scene, c):
    """Hook, a bold number: a stopwatch dial sweeps while a big number and its unit slam in; the ask lands."""
    c.text(scene, "tag", "", LIMITS["minutedial.tag"], required=False)
    c.text(scene, "big", "", LIMITS["minutedial.big"])
    c.text(scene, "unit", "", LIMITS["minutedial.unit"], required=False)
    c.text(scene, "ask", "", LIMITS["minutedial.ask"])


def check_matcry(scene, c):
    """The dad moment: a play mat seen from the side; the baby (bow, name tag) lies on her tummy, her face drops onto the
    mat and she cries (cryAt); a dad sits beside her and scratches his head; a thought chip."""
    c.text(scene, "name", "", LIMITS["matcry.name"])
    c.text(scene, "chip", "", LIMITS["matcry.chip"], required=False)


def check_musclemap(scene, c):
    """What and why: the tummy baby lifts her head on a mat; each part (neck, shoulder, arm) glows as its label lands;
    a head-shape chip with its source."""
    c.text(scene, "title", "", LIMITS["musclemap.title"], required=False)
    for i, it in enumerate(c.entries(scene, "parts", "", LIMITS["musclemap.parts"])):
        if not isinstance(it, dict):
            c.error(f"parts[{i}]", 'must be an object like {"part": "neck", "text": "Leeg", "at": "c1"}')
            continue
        if it.get("part") not in MUSCLE_PARTS:
            c.error(f"parts[{i}].part", f"must be one of {', '.join(MUSCLE_PARTS)}")
        c.text(it, "text", f"parts[{i}].", LIMITS["musclemap.text"])
    c.text(scene, "src", "", LIMITS["musclemap.src"], required=False)
    c.text(scene, "chip", "", LIMITS["musclemap.chip"], required=False)
    c.text(scene, "chipSrc", "", LIMITS["musclemap.chipSrc"], required=False)


def check_tummyclock(scene, c):
    """How much: bars grow like stairs, one per step, each with a small clock face whose hand sweeps; the label sits on the
    bar and the text under it; the source."""
    c.text(scene, "title", "", LIMITS["tummyclock.title"], required=False)
    for i, it in enumerate(c.entries(scene, "steps", "", LIMITS["tummyclock.steps"])):
        if not isinstance(it, dict):
            c.error(f"steps[{i}]", 'must be an object like {"label": "3-5 min", "text": "2-3 beses sa isang araw", "at": "c1"}')
            continue
        c.text(it, "label", f"steps[{i}].", LIMITS["tummyclock.label"])
        c.text(it, "text", f"steps[{i}].", LIMITS["tummyclock.text"])
    c.text(scene, "src", "", LIMITS["tummyclock.src"], required=False)


def check_trickgrid(scene, c):
    """Tricks for a baby who fusses: cards pop into a 2x2 grid, each with a moving doodle (baby on a chest that rises and
    falls, a rolling towel, a rattle that shakes, a diaper with sparkles) and its source; a note chip."""
    c.text(scene, "title", "", LIMITS["trickgrid.title"], required=False)
    for i, it in enumerate(c.entries(scene, "cards", "", LIMITS["trickgrid.cards"])):
        if not isinstance(it, dict):
            c.error(f"cards[{i}]", 'must be an object like {"icon": "toy", "text": "Laruan sa harap", "src": "AAP", "at": "c1"}')
            continue
        if it.get("icon") not in TRICK_ICONS:
            c.error(f"cards[{i}].icon", f"must be one of {', '.join(TRICK_ICONS)}")
        c.text(it, "text", f"cards[{i}].", LIMITS["trickgrid.text"])
        c.text(it, "src", f"cards[{i}].", LIMITS["trickgrid.src"], required=False)
    c.text(scene, "note", "", LIMITS["trickgrid.note"], required=False)


def check_awakerule(scene, c):
    """The rule: the tummy baby on a mat with a watching eye above; at moveAt she yawns, an arrow swings her into a crib
    where she lies on her back and sleeps; rule rows tick in."""
    c.text(scene, "title", "", LIMITS["awakerule.title"], required=False)
    _items(scene, c, "rows", LIMITS["awakerule.rows"], LIMITS["awakerule.row"], "a rule that ticks in")
    c.text(scene, "src", "", LIMITS["awakerule.src"], required=False)


def check_headcheck(scene, c):
    """When to talk to the pedia: a baby head seen from above that tilts and turns; a teal tier label; flag rows slide in;
    the source; a stamp (stampAt)."""
    c.text(scene, "title", "", LIMITS["headcheck.title"], required=False)
    c.text(scene, "label", "", LIMITS["headcheck.label"], required=False)
    _items(scene, c, "items", LIMITS["headcheck.items"], LIMITS["headcheck.item"], "a red flag")
    c.text(scene, "src", "", LIMITS["headcheck.src"], required=False)
    c.text(scene, "stamp", "", LIMITS["headcheck.stamp"], required=False)


def check_matrefs(scene, c):
    """The sources scene: a play-mat card with coloured squares; each numbered source rolls in on a square and a check
    pops; a "checked MM/YYYY" date; a chip."""
    c.text(scene, "headline", "", LIMITS["matrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["matrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP · HealthyChildren", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["matrefs.name"])
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["matrefs.chip"], required=False)


def check_chesthug(scene, c):
    """The closing teal card; under it a dad lying back with the baby on his chest, his chest rising and falling, a heart."""
    c.text(scene, "tag", "", LIMITS["chesthug.tag"])
    _items(scene, c, "lines", LIMITS["chesthug.lines"], LIMITS["chesthug.line"], "*amber* markup")


# ---------- Dad Lesson #8 (ep208, bungang-araw / heat rash): powdermyth, balotbaby, sweatpore, rashmap, coolkit, skipshelf, rashtiers, sampayrefs, breezecard ----------
RASH_SPOTS = ("neck", "chest", "back", "hairline", "diaper")
COOL_ICONS = ("shirt", "fan", "cloth")
SKIP_ICONS = ("powder", "cream", "layers")
TIER_TONES = ("coral", "teal")


def check_powdermyth(scene, c):
    """Hook, a myth: a powder bottle tilts and puffs clouds over a baby's neck; the ask lands; at stampAt a coral X draws
    over the bottle and a stamp slams; a source chip."""
    c.text(scene, "tag", "", LIMITS["powdermyth.tag"], required=False)
    c.text(scene, "ask", "", LIMITS["powdermyth.ask"])
    c.text(scene, "stamp", "", LIMITS["powdermyth.stamp"], required=False)
    c.text(scene, "src", "", LIMITS["powdermyth.src"], required=False)


def check_balotbaby(scene, c):
    """The dad moment: a dad (man) holds the baby (bow, name tag) against his shoulder in a warm room; heat waves rise,
    sweat drops roll off her neck; a thought chip."""
    c.text(scene, "name", "", LIMITS["balotbaby.name"])
    c.text(scene, "chip", "", LIMITS["balotbaby.chip"], required=False)


def check_sweatpore(scene, c):
    """What it is: a skin cross-section; sweat climbs a duct from the coiled gland, hits a plug and pools; a red bump
    swells on top; numbered steps land; a cause chip with its source."""
    c.text(scene, "title", "", LIMITS["sweatpore.title"], required=False)
    _items(scene, c, "steps", LIMITS["sweatpore.steps"], LIMITS["sweatpore.step"], "a numbered step")
    c.text(scene, "chip", "", LIMITS["sweatpore.chip"], required=False)
    c.text(scene, "chipSrc", "", LIMITS["sweatpore.chipSrc"], required=False)


def check_rashmap(scene, c):
    """Where it shows: a front-facing baby; at each spot's beat red dots pop at that spot and a label tag swings in on a
    leader line; the source; a chip."""
    c.text(scene, "title", "", LIMITS["rashmap.title"], required=False)
    seen = set()
    for i, it in enumerate(c.entries(scene, "spots", "", LIMITS["rashmap.spots"])):
        if not isinstance(it, dict):
            c.error(f"spots[{i}]", 'must be an object like {"spot": "neck", "text": "Leeg", "at": "c0+0.6"}')
            continue
        if it.get("spot") not in RASH_SPOTS:
            c.error(f"spots[{i}].spot", f"must be one of {', '.join(RASH_SPOTS)}")
        elif it["spot"] in seen:
            c.error(f"spots[{i}].spot", "each spot only once")
        seen.add(it.get("spot"))
        c.text(it, "text", f"spots[{i}].", LIMITS["rashmap.text"])
    c.text(scene, "src", "", LIMITS["rashmap.src"], required=False)
    c.text(scene, "chip", "", LIMITS["rashmap.chip"], required=False)
    c.text(scene, "chipSrc", "", LIMITS["rashmap.chipSrc"], required=False)


def check_coolkit(scene, c):
    """How to cool her down: rows slide in, each with a moving doodle on the left (a loose shirt swaying on a hanger, a
    fan far away whose blades spin and blow soft breeze lines, a damp cloth that drips then pats dry) and its source."""
    c.text(scene, "title", "", LIMITS["coolkit.title"], required=False)
    for i, it in enumerate(c.entries(scene, "rows", "", LIMITS["coolkit.rows"])):
        if not isinstance(it, dict):
            c.error(f"rows[{i}]", 'must be an object like {"icon": "fan", "text": "Fan na malayo", "src": "NIH", "at": "c1"}')
            continue
        if it.get("icon") not in COOL_ICONS:
            c.error(f"rows[{i}].icon", f"must be one of {', '.join(COOL_ICONS)}")
        c.text(it, "text", f"rows[{i}].", LIMITS["coolkit.text"])
        c.text(it, "src", f"rows[{i}].", LIMITS["coolkit.src"], required=False)


def check_skipshelf(scene, c):
    """What to skip: items stand on a wooden shelf (a powder bottle, a cream tube and jar, a stack of folded clothes);
    each lands, then a coral X draws over it and it greys out; a why chip with its source."""
    c.text(scene, "title", "", LIMITS["skipshelf.title"], required=False)
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["skipshelf.items"])):
        if not isinstance(it, dict):
            c.error(f"items[{i}]", 'must be an object like {"icon": "powder", "text": "Polbo", "at": "c0+0.5"}')
            continue
        if it.get("icon") not in SKIP_ICONS:
            c.error(f"items[{i}].icon", f"must be one of {', '.join(SKIP_ICONS)}")
        c.text(it, "text", f"items[{i}].", LIMITS["skipshelf.text"])
    c.text(scene, "why", "", LIMITS["skipshelf.why"], required=False)
    c.text(scene, "whySrc", "", LIMITS["skipshelf.whySrc"], required=False)


def check_rashtiers(scene, c):
    """Red flags: a "usually clears" note with three day squares whose dots fade; then one or two tier cards (coral, teal)
    with a label, rows that slide in and a source chip; each tier card's alert icon pulses."""
    c.text(scene, "title", "", LIMITS["rashtiers.title"], required=False)
    c.text(scene, "note", "", LIMITS["rashtiers.note"], required=False)
    c.text(scene, "noteSrc", "", LIMITS["rashtiers.noteSrc"], required=False)
    for i, tr in enumerate(c.entries(scene, "tiers", "", LIMITS["rashtiers.tiers"])):
        if not isinstance(tr, dict):
            c.error(f"tiers[{i}]", 'must be an object like {"label": "PEDIA AGAD", "tone": "coral", "items": [...]}')
            continue
        c.text(tr, "label", f"tiers[{i}].", LIMITS["rashtiers.label"])
        if tr.get("tone", "coral") not in TIER_TONES:
            c.error(f"tiers[{i}].tone", f"must be one of {', '.join(TIER_TONES)}")
        c.text(tr, "src", f"tiers[{i}].", LIMITS["rashtiers.src"], required=False)
        _items(tr, c, "items", LIMITS["rashtiers.items"], LIMITS["rashtiers.item"], "a red flag")


def check_sampayrefs(scene, c):
    """The sources scene: a "MGA PINAGBATAYAN · checked MM/YYYY" tag; two clotheslines; each numbered source drops onto a
    line as a hanging card, pegged with a clothespin, and swings; a chip."""
    c.text(scene, "headline", "", LIMITS["sampayrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["sampayrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["sampayrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["sampayrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["sampayrefs.chip"], required=False)


def check_breezecard(scene, c):
    """The closing teal card; under it the baby asleep on her back in a light onesie, a fan far off blowing soft breeze
    lines, a heart."""
    c.text(scene, "tag", "", LIMITS["breezecard.tag"])
    _items(scene, c, "lines", LIMITS["breezecard.lines"], LIMITS["breezecard.line"], "*amber* markup")


# ---------- Dad Lesson #9 (ep209, baby poop colors): diaperpeek, changemat, daystrip, milkpair, swatchfan, alarmswatch, wipesrefs, cleancard ----------
POOP_DAY_COLORS = ("meconium", "yellowgreen", "yellow")
POOP_FEED_ICONS = ("breast", "formula")
POOP_FEED_COLORS = ("mustard", "tan")
POOP_OK_COLORS = ("yellow", "green", "brown")
POOP_FLAG_COLORS = ("red", "black", "white")


def check_diaperpeek(scene, c):
    """Hook, a question to the viewer: a diaper on a changing mat; at openAt its front flap folds down on a green smudge
    and a "?" bounces; the ask lands; an optional note chip at noteAt."""
    c.text(scene, "tag", "", LIMITS["diaperpeek.tag"], required=False)
    c.text(scene, "ask", "", LIMITS["diaperpeek.ask"])
    c.text(scene, "note", "", LIMITS["diaperpeek.note"], required=False)


def check_changemat(scene, c):
    """The dad moment: a dad (man) leans over a changing mat where the baby (bow, name tag) kicks her legs; a fresh diaper
    waits; dad scratches his head; a thought chip."""
    c.text(scene, "name", "", LIMITS["changemat.name"])
    c.text(scene, "chip", "", LIMITS["changemat.chip"], required=False)


def check_daystrip(scene, c):
    """The first days: a strip of diaper cards joined by arrows; each card's swatch fills with its colour as it lands,
    with a small label above and the text under it; a source line; a "normal" chip."""
    c.text(scene, "title", "", LIMITS["daystrip.title"], required=False)
    for i, it in enumerate(c.entries(scene, "steps", "", LIMITS["daystrip.steps"])):
        if not isinstance(it, dict):
            c.error(f"steps[{i}]", 'must be an object like {"color": "meconium", "label": "First few days", "text": "Meconium", "at": "c0"}')
            continue
        if it.get("color") not in POOP_DAY_COLORS:
            c.error(f"steps[{i}].color", f"must be one of {', '.join(POOP_DAY_COLORS)}")
        c.text(it, "label", f"steps[{i}].", LIMITS["daystrip.label"], required=False)
        c.text(it, "text", f"steps[{i}].", LIMITS["daystrip.text"])
    c.text(scene, "src", "", LIMITS["daystrip.src"], required=False)
    c.text(scene, "chip", "", LIMITS["daystrip.chip"], required=False)


def check_milkpair(scene, c):
    """Breastfed vs formula: two cards side by side, each with a moving doodle (a milk drop with a heart, a bottle that
    tips), a colour swatch that fills, and one or two lines; a source line."""
    c.text(scene, "title", "", LIMITS["milkpair.title"], required=False)
    for i, it in enumerate(c.entries(scene, "sides", "", LIMITS["milkpair.sides"])):
        if not isinstance(it, dict):
            c.error(f"sides[{i}]", 'must be an object like {"icon": "breast", "label": "Breastfed", "color": "mustard", "lines": ["..."], "at": "c0"}')
            continue
        if it.get("icon") not in POOP_FEED_ICONS:
            c.error(f"sides[{i}].icon", f"must be one of {', '.join(POOP_FEED_ICONS)}")
        if it.get("color") not in POOP_FEED_COLORS:
            c.error(f"sides[{i}].color", f"must be one of {', '.join(POOP_FEED_COLORS)}")
        c.text(it, "label", f"sides[{i}].", LIMITS["milkpair.label"])
        lines = c.entries(it, "lines", f"sides[{i}].", LIMITS["milkpair.lines"])
        for k, ln in enumerate(lines):
            if not (is_text(ln) and len(ln) <= LIMITS["milkpair.line"]):
                c.error(f"sides[{i}].lines[{k}]", f"must be text up to {LIMITS['milkpair.line']} characters")
    c.text(scene, "src", "", LIMITS["milkpair.src"], required=False)


def check_swatchfan(scene, c):
    """All normal: a paint-swatch fan opens; each colour chip fans out and gets a tick; a source line; an optional note
    card and tip chip with their sources."""
    c.text(scene, "title", "", LIMITS["swatchfan.title"], required=False)
    for i, it in enumerate(c.entries(scene, "chips", "", LIMITS["swatchfan.chips"])):
        if not isinstance(it, dict):
            c.error(f"chips[{i}]", 'must be an object like {"color": "green", "text": "Green", "at": "c0+1"}')
            continue
        if it.get("color") not in POOP_OK_COLORS:
            c.error(f"chips[{i}].color", f"must be one of {', '.join(POOP_OK_COLORS)}")
        c.text(it, "text", f"chips[{i}].", LIMITS["swatchfan.text"])
    for k in ("src", "note", "noteSrc", "tip", "tipSrc"):
        c.text(scene, k, "", LIMITS["swatchfan." + k], required=False)


def check_alarmswatch(scene, c):
    """Red flags: a coral "PEDIA AGAD" bar with a ringing bell; big colour swatches (red, black, white) drop in, each with
    a "!" and its text; a source; then a teal "kausapin si pedia" row at talkAt."""
    c.text(scene, "title", "", LIMITS["alarmswatch.title"], required=False)
    c.text(scene, "label", "", LIMITS["alarmswatch.label"], required=False)
    c.text(scene, "src", "", LIMITS["alarmswatch.src"], required=False)
    for i, it in enumerate(c.entries(scene, "swatches", "", LIMITS["alarmswatch.swatches"])):
        if not isinstance(it, dict):
            c.error(f"swatches[{i}]", 'must be an object like {"color": "red", "text": "Pula o may dugo", "at": "c1"}')
            continue
        if it.get("color") not in POOP_FLAG_COLORS:
            c.error(f"swatches[{i}].color", f"must be one of {', '.join(POOP_FLAG_COLORS)}")
        c.text(it, "text", f"swatches[{i}].", LIMITS["alarmswatch.text"])
    for k in ("talk", "talkLabel", "talkSrc"):
        c.text(scene, k, "", LIMITS["alarmswatch." + k], required=False)


def check_wipesrefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a baby-wipes pack whose lid
    pops; each numbered source pulls out of it like a wipe and lands in the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["wipesrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["wipesrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["wipesrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["wipesrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["wipesrefs.chip"], required=False)


def check_cleancard(scene, c):
    """The closing teal card; under it the baby on her back in a fresh diaper, kicking happily, sparkles and a heart."""
    c.text(scene, "tag", "", LIMITS["cleancard.tag"])
    _items(scene, c, "lines", LIMITS["cleancard.lines"], LIMITS["cleancard.line"], "*amber* markup")


# ---------- Dad Lesson #10 (ep210, umbilical cord care): stumphook, cordworry, airfold, spongebath, stumpdays, navelalarm, kitrefs, navelcard ----------
CORD_TIP_ICONS = ("basin", "swab", "hand")
CORD_FLAG_ICONS = ("blood", "red", "smell", "cry", "sleepy")


def check_stumphook(scene, c):
    """Hook, the answer first: a close-up baby tummy with the clamped cord stump; an alcohol bottle and cotton ball lean
    in, a coral X draws over them at xAt and they slide away, a stamp slams; breeze lines blow over the stump; a note."""
    for k in ("tag", "stamp", "note"):
        c.text(scene, k, "", LIMITS["stumphook." + k], required=False)
    c.text(scene, "ask", "", LIMITS["stumphook.ask"])


def check_cordworry(scene, c):
    """The dad moment: a dad (man) leans over the baby (bow, name tag) on her back, a cotton ball shaking in his hand
    over her cord stump; a sweat drop, a "?" and a thought chip."""
    c.text(scene, "name", "", LIMITS["cordworry.name"])
    c.text(scene, "chip", "", LIMITS["cordworry.chip"], required=False)


def _cord_rows(scene, c, key, kind, icons=None):
    for i, it in enumerate(c.entries(scene, key, "", LIMITS[f"{kind}.{key}"])):
        if not isinstance(it, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"text": "...", "at": "c1"}')
            continue
        if icons and it.get("icon") not in icons:
            c.error(f"{key}[{i}].icon", f"must be one of {', '.join(icons)}")
        c.text(it, "text", f"{key}[{i}].", LIMITS[f"{kind}.text"])


def check_airfold(scene, c):
    """Keep it dry: the baby's tummy and diaper; the diaper's front folds down below the stump and breeze lines blow
    over it; rows tick in beside it, each with an optional source; a source line."""
    c.text(scene, "title", "", LIMITS["airfold.title"], required=False)
    _cord_rows(scene, c, "rows", "airfold")
    for i, it in enumerate(scene.get("rows") or []):
        if isinstance(it, dict):
            c.text(it, "src", f"rows[{i}].", LIMITS["airfold.src"], required=False)


def check_spongebath(scene, c):
    """Cleaning: tip cards drop in, each with a moving doodle (a sponge squeezed over a basin, a cotton swab dabbing,
    a hand that reaches for the stump and gets a coral X); a source line."""
    c.text(scene, "title", "", LIMITS["spongebath.title"], required=False)
    _cord_rows(scene, c, "tips", "spongebath", CORD_TIP_ICONS)
    c.text(scene, "src", "", LIMITS["spongebath.src"], required=False)


def check_stumpdays(scene, c):
    """Timing: a week ruler draws itself; a marker slides along it while the stump shrinks, then drops off at the last
    mark; marks land with a label and text; a source; a note card with its source."""
    c.text(scene, "title", "", LIMITS["stumpdays.title"], required=False)
    for i, it in enumerate(c.entries(scene, "marks", "", LIMITS["stumpdays.marks"])):
        if not isinstance(it, dict):
            c.error(f"marks[{i}]", 'must be an object like {"label": "Week 1", "text": "Natutuyo", "at": "c0"}')
            continue
        c.text(it, "label", f"marks[{i}].", LIMITS["stumpdays.label"])
        c.text(it, "text", f"marks[{i}].", LIMITS["stumpdays.text"])
    for k in ("src", "note", "noteSrc"):
        c.text(scene, k, "", LIMITS["stumpdays." + k], required=False)


def check_navelalarm(scene, c):
    """Red flags: a coral "PEDIA AGAD" bar with a flashing siren; rows slide in, each with a moving icon (a blood drop,
    a red ring, stink lines, a crying face, a sleepy face); a source; a teal "kausapin si pedia" card at talkAt."""
    for k in ("title", "label", "src", "talk", "talkLabel", "talkSrc"):
        c.text(scene, k, "", LIMITS["navelalarm." + k], required=False)
    _cord_rows(scene, c, "rows", "navelalarm", CORD_FLAG_ICONS)


def check_kitrefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a first-aid kit whose lid
    swings open; each numbered source rises out of it and lands in the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["kitrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["kitrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["kitrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["kitrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["kitrefs.chip"], required=False)


def check_navelcard(scene, c):
    """The closing teal card; under it the baby (bow) on her back on a mat with a healed belly button, kicking softly,
    a heart beating over her tummy, sparkles."""
    c.text(scene, "tag", "", LIMITS["navelcard.tag"])
    _items(scene, c, "lines", LIMITS["navelcard.lines"], LIMITS["navelcard.line"], "*amber* markup")


# ---------- AI Dad Hack #19 (ep119, Todoist connector: tomorrow's tasks, assigned): twominds, twosetup, nightsend, assignlist, nightcheck ----------
def check_twominds(scene, c):
    """A POV hook at night: a coral "POV:" line, two parents (left dad, right mom drawn as a woman) under a moon, a
    thought cloud over each where 2 to 4 task chips pop in; chips both of them hold light up with an "x2" badge; a
    stamp slams on (stampAt)."""
    c.text(scene, "pov", "", LIMITS["twominds.pov"])
    for side in ("left", "right"):
        node = scene.get(side)
        if not isinstance(node, dict):
            c.error(side, 'must be an object like {"who": "Ako", "items": ["Diapers", "Labada"]}')
            continue
        c.text(node, "who", f"{side}.", LIMITS["twominds.who"])
        _line_items(c, node, "items", LIMITS["twominds.items"], LIMITS["twominds.item"])
    c.text(scene, "stamp", "", LIMITS["twominds.stamp"], required=False)


def check_twosetup(scene, c):
    """Set up once, in two apps: two side-by-side cards (head + 1 to 3 steps that tick in at their beats), a dashed
    link between them that draws and a badge on it (badgeAt); 0 to 2 chips below."""
    for i, col in enumerate(c.entries(scene, "cols", "", LIMITS["twosetup.cols"])):
        if not isinstance(col, dict):
            c.error(f"cols[{i}]", 'must be an object like {"head": "Todoist", "steps": ["..."]}')
            continue
        c.text(col, "head", f"cols[{i}].", LIMITS["twosetup.head"])
        _line_items(c, col, "steps", LIMITS["twosetup.steps"], LIMITS["twosetup.step"])
    c.text(scene, "badge", "", LIMITS["twosetup.badge"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["twosetup.chips"], LIMITS["twosetup.chip"])


def check_nightsend(scene, c):
    """The one message at night: a phone with a dim lamp glow and a time chip; a connector pill switches on (toggleAt);
    the prompt (1 to 7 lines) types into the field; the send arrow is tapped (sendAt); a tool card whose task ticks
    fill in (toolAt, count ticks); a done chip (doneAt)."""
    c.text(scene, "time", "", LIMITS["nightsend.time"], required=False)
    c.text(scene, "toggle", "", LIMITS["nightsend.toggle"], required=False)
    _line_items(c, scene, "prompt", LIMITS["nightsend.prompt"], LIMITS["nightsend.line"])
    c.text(scene, "tool", "", LIMITS["nightsend.tool"], required=False)
    if "count" in scene and (not isinstance(scene["count"], int) or isinstance(scene["count"], bool) or not 1 <= scene["count"] <= 8):
        c.error("count", "must be a whole number from 1 to 8")
    c.text(scene, "done", "", LIMITS["nightsend.done"], required=False)


def check_assignlist(scene, c):
    """The result: a task-list card (title) whose 2 to 5 rows drop in at their beats, each with a time, the task and an
    assignee chip (who; the first distinct name is teal, the second coral) and a round checkbox; then a phone peeks
    in from the right and a notification slides down on it (ping, pingFrom, pingAt); an optional note chip."""
    c.text(scene, "title", "", LIMITS["assignlist.title"])
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["assignlist.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"time": "10 AM", "text": "Bath", "who": "Ako"}')
            continue
        c.text(r, "time", f"rows[{i}].", LIMITS["assignlist.time"])
        c.text(r, "text", f"rows[{i}].", LIMITS["assignlist.text"])
        c.text(r, "who", f"rows[{i}].", LIMITS["assignlist.who"])
    c.text(scene, "ping", "", LIMITS["assignlist.ping"], required=False)
    c.text(scene, "pingFrom", "", LIMITS["assignlist.pingFrom"], required=False)
    c.text(scene, "note", "", LIMITS["assignlist.note"], required=False)


def check_nightcheck(scene, c):
    """The catch: a clipboard under a small desk lamp; 2 to 4 check rows, a magnifier glides onto each at its beat and
    its box ticks; an optional amber note (noteAt)."""
    c.text(scene, "title", "", LIMITS["nightcheck.title"], required=False)
    _line_items(c, scene, "checks", LIMITS["nightcheck.checks"], LIMITS["nightcheck.check"])
    c.text(scene, "note", "", LIMITS["nightcheck.note"], required=False)


# ---------- AI Dad Hack #20 (ep120, Canva connector: monthsary card): mcardq, linkonce, brewsend, optpick, exportduo ----------
OPTPICK_EMOJI = ("🐰", "⭐", "☁️", "💗", "🌙", "🌸")


def check_mcardq(scene, c):
    """A question hook: the question (1 or 2 lines) rises in; a blank card with a pencil scribbling on it and a clock chip
    (clock) that gets crossed out (crossAt); the card fills in pink with its text (card, cardAt); a stamp (stampAt)."""
    _line_items(c, scene, "ask", LIMITS["mcardq.ask"], LIMITS["mcardq.line"])
    c.text(scene, "card", "", LIMITS["mcardq.card"])
    c.text(scene, "clock", "", LIMITS["mcardq.clock"], required=False)
    c.text(scene, "stamp", "", LIMITS["mcardq.stamp"], required=False)


def check_linkonce(scene, c):
    """Connect once: a browser card with the site in its address bar; 3 to 6 menu steps pop in as pills with arrows; a
    sign-in sheet slides up (signin, signinAt) and its switch flips to a done label (done); 0 to 2 chips below."""
    c.text(scene, "site", "", LIMITS["linkonce.site"])
    _line_items(c, scene, "steps", LIMITS["linkonce.steps"], LIMITS["linkonce.step"])
    c.text(scene, "signin", "", LIMITS["linkonce.signin"], required=False)
    c.text(scene, "done", "", LIMITS["linkonce.done"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["linkonce.chips"], LIMITS["linkonce.chip"])


def check_brewsend(scene, c):
    """The one message in the morning: a sunny window, a steaming mug, a phone; a connector pill switches on (toggleAt),
    the prompt (1 to 6 lines) types, Send is tapped (sendAt), a work chip (work, workAt) with three shimmering
    design placeholders."""
    c.text(scene, "time", "", LIMITS["brewsend.time"], required=False)
    c.text(scene, "toggle", "", LIMITS["brewsend.toggle"], required=False)
    _line_items(c, scene, "prompt", LIMITS["brewsend.prompt"], LIMITS["brewsend.line"])
    c.text(scene, "work", "", LIMITS["brewsend.work"], required=False)


def check_optpick(scene, c):
    """The result: 2 or 3 design options (doodle cards with name and sub, each with an emoji art and a label) drop in;
    a finger taps one (pick, pickAt), the others fade and it grows to the middle; a badge (badgeAt) and an edit chip
    (editAt)."""
    c.text(scene, "title", "", LIMITS["optpick.title"], required=False)
    c.text(scene, "name", "", LIMITS["optpick.name"], required=False)
    c.text(scene, "sub", "", LIMITS["optpick.sub"], required=False)
    opts = c.entries(scene, "options", "", LIMITS["optpick.options"])
    for i, o in enumerate(opts):
        if not isinstance(o, dict):
            c.error(f"options[{i}]", 'must be an object like {"art": "🐰", "label": "Pink bunny"}')
            continue
        if o.get("art") not in OPTPICK_EMOJI:
            c.error(f"options[{i}].art", f"must be one of {' '.join(OPTPICK_EMOJI)}")
        c.text(o, "label", f"options[{i}].", LIMITS["optpick.label"])
    pick = scene.get("pick")
    if not isinstance(pick, int) or isinstance(pick, bool) or not 0 <= pick < max(1, len(opts)):
        c.error("pick", "must be the index (from 0) of one of the options")
    c.text(scene, "badge", "", LIMITS["optpick.badge"], required=False)
    c.text(scene, "edit", "", LIMITS["optpick.edit"], required=False)


def check_exportduo(scene, c):
    """Export: a small card flies into two tiles, each a file format with what it is for (outs: exactly 2 of
    {"fmt", "use", "at"}), a download arrow bounces in each; 0 to 3 note strips below (strings or {"text", "at"}; the
    first amber)."""
    c.text(scene, "title", "", LIMITS["exportduo.title"], required=False)
    for i, o in enumerate(c.entries(scene, "outs", "", LIMITS["exportduo.outs"])):
        if not isinstance(o, dict):
            c.error(f"outs[{i}]", 'must be an object like {"fmt": "PNG", "use": "Family group chat"}')
            continue
        c.text(o, "fmt", f"outs[{i}].", LIMITS["exportduo.fmt"])
        c.text(o, "use", f"outs[{i}].", LIMITS["exportduo.use"])
    if "notes" in scene:
        _line_items(c, scene, "notes", LIMITS["exportduo.notes"], LIMITS["exportduo.note"])


# ---------- Dad Lesson #11 (ep211, teething myths): toothmyth, droolbib, toothtime, nocause, gumsigns, coolring, toothalarm, toothrefs, smilecard ----------
TEETH_NO_ICONS = ("fever", "diarrhea")
TEETH_TIP_ICONS = ("finger", "ring", "cloth", "necklace")
TEETH_FLAG_ICONS = ("fever", "diarrhea", "cry")


def _tq_rows(scene, c, key, kind, icons=None, src=False):
    for i, it in enumerate(c.entries(scene, key, "", LIMITS[f"{kind}.{key}"])):
        if not isinstance(it, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"text": "...", "at": "c1"}')
            continue
        if icons and it.get("icon") not in icons:
            c.error(f"{key}[{i}].icon", f"must be one of {', '.join(icons)}")
        c.text(it, "text", f"{key}[{i}].", LIMITS[f"{kind}.text"])
        if src:
            c.text(it, "src", f"{key}[{i}].", LIMITS[f"{kind}.src"], required=False)


def check_toothmyth(scene, c):
    """Myth hook: a baby face (bow) with a thermometer sticking out of her mouth and a little tooth chip; a coral X draws
    over the thermometer at xAt and it drops away, a MYTH stamp slams, drool drips; a note."""
    for k in ("tag", "stamp", "note"):
        c.text(scene, k, "", LIMITS["toothmyth." + k], required=False)
    c.text(scene, "ask", "", LIMITS["toothmyth.ask"])


def check_droolbib(scene, c):
    """The dad moment: a dad (man) holds the baby (bow, name tag, bib) upright; drool drops fall onto her bib, which
    darkens; a Lola speech chip at chipAt."""
    c.text(scene, "name", "", LIMITS["droolbib.name"])
    c.text(scene, "chip", "", LIMITS["droolbib.chip"], required=False)


def check_toothtime(scene, c):
    """Timing: a gum arch; drool drips at the first mark, the first tooth pushes up through the gum at the second, a
    question mark wobbles at the third; mark cards (label + text) stack in beside it; a source line."""
    c.text(scene, "title", "", LIMITS["toothtime.title"], required=False)
    for i, it in enumerate(c.entries(scene, "marks", "", LIMITS["toothtime.marks"])):
        if not isinstance(it, dict):
            c.error(f"marks[{i}]", 'must be an object like {"label": "6 months", "text": "First tooth", "at": "c1"}')
            continue
        c.text(it, "label", f"marks[{i}].", LIMITS["toothtime.label"])
        c.text(it, "text", f"marks[{i}].", LIMITS["toothtime.text"])
    c.text(scene, "src", "", LIMITS["toothtime.src"], required=False)


def check_nocause(scene, c):
    """Myth bust: a tooth with an arrow to one or two cards (a thermometer, a diaper); the arrow snaps and a coral X
    draws over each card; a source line; a note card at noteAt."""
    c.text(scene, "title", "", LIMITS["nocause.title"], required=False)
    _tq_rows(scene, c, "items", "nocause", TEETH_NO_ICONS)
    for k in ("src", "note"):
        c.text(scene, k, "", LIMITS["nocause." + k], required=False)


def check_gumsigns(scene, c):
    """The real signs: a big baby face (bow) chewing on her fist, drool dripping; sign chips pop in around her one by
    one; a source line."""
    c.text(scene, "title", "", LIMITS["gumsigns.title"], required=False)
    _tq_rows(scene, c, "signs", "gumsigns")
    c.text(scene, "src", "", LIMITS["gumsigns.src"], required=False)


def check_coolring(scene, c):
    """How to help: tip rows drop in, each with a moving doodle (a clean finger rubbing a gum, a teething ring going
    into a fridge with a crossed-out freezer, a cloth wiping drool, a necklace that gets a coral X); a source line."""
    c.text(scene, "title", "", LIMITS["coolring.title"], required=False)
    _tq_rows(scene, c, "tips", "coolring", TEETH_TIP_ICONS)
    c.text(scene, "src", "", LIMITS["coolring.src"], required=False)


def check_toothalarm(scene, c):
    """Red flags: a coral "PEDIA AGAD" bar with a ringing phone; rows slide in, each with a moving icon (a thermometer
    whose level climbs, a diaper with wavy lines, a crying face with tears); a source; a teal "kausapin si pedia" card."""
    for k in ("title", "label", "src", "talk", "talkLabel", "talkSrc"):
        c.text(scene, k, "", LIMITS["toothalarm." + k], required=False)
    _tq_rows(scene, c, "rows", "toothalarm", TEETH_FLAG_ICONS)


def check_toothrefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a toothbrush cup whose
    brush pops up as each numbered source slides into the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["toothrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["toothrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["toothrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["toothrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["toothrefs.chip"], required=False)


def check_smilecard(scene, c):
    """The closing teal card; under it the baby (bow) gives a big gummy smile, her cheeks glow, hearts float up."""
    c.text(scene, "tag", "", LIMITS["smilecard.tag"])
    _items(scene, c, "lines", LIMITS["smilecard.lines"], LIMITS["smilecard.line"], "*amber* markup")


# ---------- AI Dad Hack #21 (ep121, baby book PDF from an interview): printpage, capswitch, bookprompt, qaloop, pdfdrop ----------
def check_printpage(scene, c):
    """Result first: a doodle printer prints a page (title, 2 to 4 rows tick in), the page slides out; a dusty, blank
    baby book (book, bookAt) sits beside it with cobwebs; an optional stamp (stampAt)."""
    c.text(scene, "title", "", LIMITS["printpage.title"])
    _line_items(c, scene, "rows", LIMITS["printpage.rows"], LIMITS["printpage.row"])
    c.text(scene, "book", "", LIMITS["printpage.book"], required=False)
    c.text(scene, "stamp", "", LIMITS["printpage.stamp"], required=False)


def check_capswitch(scene, c):
    """Turn it on: a phone settings screen; the menu path (2 to 4 steps) lights row by row, then a big toggle row
    (toggle) slides in and its switch flips on (onAt); 0 to 2 chips below (the first amber)."""
    _line_items(c, scene, "path", LIMITS["capswitch.path"], LIMITS["capswitch.step"])
    c.text(scene, "toggle", "", LIMITS["capswitch.toggle"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["capswitch.chips"], LIMITS["capswitch.chip"])


def check_bookprompt(scene, c):
    """The ask at night: a dark window with a moon and twinkling stars, a phone whose mic is tapped (micAt) and pulses;
    the prompt (2 to 7 lines) writes in, a highlighter sweeps the key line (mark, markAt), Send (sendAt)."""
    c.text(scene, "time", "", LIMITS["bookprompt.time"], required=False)
    _line_items(c, scene, "prompt", LIMITS["bookprompt.prompt"], LIMITS["bookprompt.line"])
    c.text(scene, "mark", "", LIMITS["bookprompt.mark"], required=False)
    mark = scene.get("mark")
    lines = [x.get("text") if isinstance(x, dict) else x for x in scene.get("prompt") or []]
    if is_text(mark) and mark not in lines:
        c.error("mark", "must be one of the prompt lines (it is the line the highlighter sweeps)")


def check_qaloop(scene, c):
    """The interview: 2 or 3 question bubbles from Claude, each answered by a dictated bubble (a mic pulses first);
    progress dots fill toward total (e.g. 5); an optional done chip (done, doneAt)."""
    for i, p in enumerate(c.entries(scene, "pairs", "", LIMITS["qaloop.pairs"])):
        if not isinstance(p, dict):
            c.error(f"pairs[{i}]", "must be an object with q and a")
            continue
        c.text(p, "q", f"pairs[{i}].", LIMITS["qaloop.q"])
        c.text(p, "a", f"pairs[{i}].", LIMITS["qaloop.a"])
    total = scene.get("total")
    if total is not None and not (isinstance(total, int) and not isinstance(total, bool) and 2 <= total <= LIMITS["qaloop.total"]):
        c.error("total", f"must be a whole number from 2 to {LIMITS['qaloop.total']}")
    c.text(scene, "done", "", LIMITS["qaloop.done"], required=False)


def check_pdfdrop(scene, c):
    """The file: a PDF file card drops into the chat (file), Download is tapped (downloadAt) and the page unfolds into a
    preview (title, 2 to 4 section bars, a dashed photo box); 0 to 2 action pills (outs); 0 to 2 note strips (notes)."""
    c.text(scene, "file", "", LIMITS["pdfdrop.file"])
    c.text(scene, "title", "", LIMITS["pdfdrop.title"], required=False)
    _line_items(c, scene, "sections", LIMITS["pdfdrop.sections"], LIMITS["pdfdrop.section"])
    c.text(scene, "photo", "", LIMITS["pdfdrop.photo"], required=False)
    if "outs" in scene:
        _line_items(c, scene, "outs", LIMITS["pdfdrop.outs"], LIMITS["pdfdrop.out"])
    if "notes" in scene:
        _line_items(c, scene, "notes", LIMITS["pdfdrop.notes"], LIMITS["pdfdrop.note"])


# ---------- AI Dad Hack #22 (ep122, Excel baby-expense tracker from receipt photos): rcptfan, snapstack, sheetask, cellgrid, weekloop ----------
def _amount(c, node, key, path, limit):
    v = node.get(key) if isinstance(node, dict) else None
    if not (isinstance(v, int) and not isinstance(v, bool) and 0 < v <= limit):
        c.error(f"{path}{key}", f"must be a whole number from 1 to {limit} (pesos, no symbol)")


def check_rcptfan(scene, c):
    """Bold claim: the claim line on top, paper receipts (2 to 6 labels) drop into a fan one by one, then fly into a
    green Excel file tile (file, fileAt) whose row counter ticks up; an optional stamp (stampAt)."""
    c.text(scene, "claim", "", LIMITS["rcptfan.claim"])
    _line_items(c, scene, "receipts", LIMITS["rcptfan.receipts"], LIMITS["rcptfan.receipt"])
    c.text(scene, "file", "", LIMITS["rcptfan.file"])
    c.text(scene, "stamp", "", LIMITS["rcptfan.stamp"], required=False)


def check_snapstack(scene, c):
    """Attach the photos: a phone chat screen; + is tapped, a menu (Camera, Photos, Files) opens and one item (pick,
    default Photos) is tapped (menuAt); photo thumbnails (2 to 6) land in the attach tray with a counter; chips below."""
    _line_items(c, scene, "photos", LIMITS["snapstack.photos"], LIMITS["snapstack.photo"])
    c.text(scene, "pick", "", LIMITS["snapstack.pick"], required=False)
    if scene.get("pick") is not None and scene.get("pick") not in ("Camera", "Photos", "Files"):
        c.error("pick", "must be Camera, Photos or Files")
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["snapstack.chips"], LIMITS["snapstack.chip"])


def check_sheetask(scene, c):
    """The prompt: a message card where the prompt (2 to 7 lines) types in, one line gets a green underline (mark,
    markAt), Send (sendAt); an optional why card (why, whyAt) with a mini column of amounts (demo) whose first cell
    changes to bump and whose total recalculates."""
    _line_items(c, scene, "prompt", LIMITS["sheetask.prompt"], LIMITS["sheetask.line"])
    c.text(scene, "mark", "", LIMITS["sheetask.mark"], required=False)
    lines = [x.get("text") if isinstance(x, dict) else x for x in scene.get("prompt") or []]
    if is_text(scene.get("mark")) and scene["mark"] not in lines:
        c.error("mark", "must be one of the prompt lines")
    if "why" in scene:
        c.text(scene, "why", "", LIMITS["sheetask.why"])
        c.text(scene, "label", "", LIMITS["sheetask.label"], required=False)
        demo = c.entries(scene, "demo", "", LIMITS["sheetask.demo"])
        for i, v in enumerate(demo):
            if not (isinstance(v, int) and not isinstance(v, bool) and 0 < v <= LIMITS["sheetask.amount"]):
                c.error(f"demo[{i}]", "must be a whole number of pesos")
        _amount(c, scene, "bump", "", LIMITS["sheetask.amount"])


def check_cellgrid(scene, c):
    """The file: an Excel file card (file) lands, Download is tapped (downloadAt), a spreadsheet unrolls with 2 to 5
    rows {date, item, cat, amount} filling in, then 1 or 2 total rows ({label, cat?, formula}; the amount is summed
    from the rows, all rows when cat is left out); a finger taps the first total (tapAt) and the formula bar shows it;
    an optional note chip."""
    c.text(scene, "file", "", LIMITS["cellgrid.file"])
    cats = set()
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["cellgrid.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"date": "12/14", "item": "Diapers", "cat": "Baby", "amount": 899}')
            continue
        c.text(r, "date", f"rows[{i}].", LIMITS["cellgrid.date"])
        c.text(r, "item", f"rows[{i}].", LIMITS["cellgrid.item"])
        c.text(r, "cat", f"rows[{i}].", LIMITS["cellgrid.cat"])
        _amount(c, r, "amount", f"rows[{i}].", LIMITS["cellgrid.amount"])
        cats.add(r.get("cat"))
    for i, x in enumerate(c.entries(scene, "totals", "", LIMITS["cellgrid.totals"])):
        if not isinstance(x, dict):
            c.error(f"totals[{i}]", 'must be an object like {"label": "Baby total", "cat": "Baby", "formula": "=SUMIF(...)"}')
            continue
        c.text(x, "label", f"totals[{i}].", LIMITS["cellgrid.label"])
        c.text(x, "formula", f"totals[{i}].", LIMITS["cellgrid.formula"])
        if not str(x.get("formula", "")).startswith("="):
            c.error(f"totals[{i}].formula", "must start with =")
        if x.get("cat") is not None and x.get("cat") not in cats:
            c.error(f"totals[{i}].cat", "must be one of the rows' categories")
    c.text(scene, "note", "", LIMITS["cellgrid.note"], required=False)


def check_weekloop(scene, c):
    """Check, then repeat: a receipt and the matching sheet row side by side, a magnifier hops between them and each
    check (1 to 3) ticks; then a "next week" tag, a message bubble with attachment chips (attach) and the ask (askAt),
    and a new file card (file2, fileAt) drops in; 0 to 2 note strips (the first amber)."""
    _line_items(c, scene, "checks", LIMITS["weekloop.checks"], LIMITS["weekloop.check"])
    c.text(scene, "tag", "", LIMITS["weekloop.tag"], required=False)
    if "attach" in scene:
        _line_items(c, scene, "attach", LIMITS["weekloop.attach"], LIMITS["weekloop.chip"])
    c.text(scene, "ask", "", LIMITS["weekloop.ask"])
    c.text(scene, "file2", "", LIMITS["weekloop.file2"])
    if "notes" in scene:
        _line_items(c, scene, "notes", LIMITS["weekloop.notes"], LIMITS["weekloop.note"])


# ---------- AI Dad Hack #23 (ep123, Claude Home Screen widget: bills board): billq, billprompt, boardbuild, pinhome, wgtcatch ----------
def check_billq(scene, c):
    """A question hook: the question on top, paper bill envelopes (3 to 9 labels) pop into a grid one by one while a big
    counter ticks up to count (with unit, e.g. "bills"); an optional stamp (stampAt)."""
    c.text(scene, "question", "", LIMITS["billq.question"])
    _line_items(c, scene, "bills", LIMITS["billq.bills"], LIMITS["billq.bill"])
    v = scene.get("count")
    if not (isinstance(v, int) and not isinstance(v, bool) and 0 < v <= LIMITS["billq.count"]):
        c.error("count", f"must be a whole number from 1 to {LIMITS['billq.count']}")
    c.text(scene, "unit", "", LIMITS["billq.unit"], required=False)
    c.text(scene, "stamp", "", LIMITS["billq.stamp"], required=False)


def check_billprompt(scene, c):
    """What a widget is, then the prompt: an explainer strip (a mini Home Screen where a live widget tile pops in among
    the app icons, explainAt) beside the explain line; below it a message card where the prompt (2 to 7 lines) types in
    and Send is tapped (sendAt); 0 to 2 chips (the first amber)."""
    c.text(scene, "explain", "", LIMITS["billprompt.explain"])
    _line_items(c, scene, "prompt", LIMITS["billprompt.prompt"], LIMITS["billprompt.line"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["billprompt.chips"], LIMITS["billprompt.chip"])


def check_boardbuild(scene, c):
    """The widget Claude builds: a widget card with a title; 3 to 6 rows {name, days, mode: manual|auto, late?} drop in
    sorted by days left; late rows (red with a LATE tag, not color alone) slide in from the bottom to the top (lateAt);
    manual rows carry a Paid button, auto rows an AUTO tag; a finger taps Paid on one manual row (paid, paidAt) and that
    row greys out with paidNote; an optional ask bubble (ask, askAt) after which the row text grows."""
    c.text(scene, "title", "", LIMITS["boardbuild.title"])
    names = []
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["boardbuild.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"name": "Meralco", "days": "4 days", "mode": "manual"}')
            continue
        c.text(r, "name", f"rows[{i}].", LIMITS["boardbuild.name"])
        c.text(r, "days", f"rows[{i}].", LIMITS["boardbuild.days"])
        if r.get("mode") not in ("manual", "auto"):
            c.error(f"rows[{i}].mode", "must be manual or auto")
        if "late" in r and not isinstance(r["late"], bool):
            c.error(f"rows[{i}].late", "must be true or false")
        names.append((r.get("name"), r.get("mode")))
    rows = [r for r in scene.get("rows") or [] if isinstance(r, dict)]
    late = [r.get("late") is True for r in rows]
    if late and any(late[i] and not all(late[:i]) for i in range(len(late))):
        c.error("rows", "late rows must come first (the board is sorted: late on top)")
    if "paid" in scene:
        if (scene["paid"], "manual") not in names:
            c.error("paid", "must be the name of a manual row")
        c.text(scene, "paidNote", "", LIMITS["boardbuild.paidNote"], required=False)
    c.text(scene, "ask", "", LIMITS["boardbuild.ask"], required=False)


def check_pinhome(scene, c):
    """Put it on the Home Screen: a doodle phone (app icons) beside a numbered step list (3 to 7 steps) where each step
    lights up as the finger taps on the phone; the widget (widget label) lands on the phone's first page (landAt); an
    optional Android strip below (android, androidAt)."""
    _line_items(c, scene, "steps", LIMITS["pinhome.steps"], LIMITS["pinhome.step"])
    c.text(scene, "widget", "", LIMITS["pinhome.widget"], required=False)
    c.text(scene, "android", "", LIMITS["pinhome.android"], required=False)


def check_wgtcatch(scene, c):
    """The honest limits: a bell with a slash and the line (e.g. "A widget, not an alarm"), an arrow to the alt chip
    (alt, altAt); then 2 to 4 fact rows with an icon each (facts) tick in."""
    c.text(scene, "line", "", LIMITS["wgtcatch.line"])
    c.text(scene, "alt", "", LIMITS["wgtcatch.alt"], required=False)
    _line_items(c, scene, "facts", LIMITS["wgtcatch.facts"], LIMITS["wgtcatch.fact"])



# ---------- AI Dad Hack #24 (ep124, ChatGPT Skydive, a ChatGPT-feature episode): soloclick, talkwave, sheetsnap, calslide,
# circlehint, holdup, usagejar; plus the optional "guide" on any scene (the parachute cursor) ----------
GUIDE_MOTIONS = ("glide", "swoop", "land", "drift", "spiral", "wiggle", "hop", "peek")


def check_guide(scene, c):
    """Optional on every type: the episode's own guide character (an original doodle cursor under a parachute), for
    episodes without Clawd. {"motion": one of GUIDE_MOTIONS, "at"?, "stops"?: [{"x", "y", "at"}]}: it comes in with its
    motion and, with stops, floats down onto each point (design px of the 1080x1920 frame) at its beat."""
    if "guide" not in scene:
        return
    g = scene["guide"]
    if not isinstance(g, dict) or g.get("motion") not in GUIDE_MOTIONS:
        return c.error("guide", f"must be an object with \"motion\" one of {list(GUIDE_MOTIONS)}")
    extra = set(g) - {"motion", "at", "stops"}
    if extra:
        c.error("guide", f"has unknown keys {sorted(extra)}")
    if "stops" in g:
        for i, st in enumerate(c.entries(g, "stops", "guide.", LIMITS["guide.stops"])):
            if not (isinstance(st, dict) and is_number(st.get("x")) and is_number(st.get("y")) and 0 <= st["x"] <= 960
                    and 250 <= st["y"] <= 1200 and "at" in st):
                c.error(f"guide.stops[{i}]", 'must be {"x": 0-960, "y": 250-1200, "at": beat}')


def check_soloclick(scene, c):
    """A "watch this" cold open: a doodle laptop with a spreadsheet where a cursor zooms from cell to cell by itself
    (clicks: 2 to 6 beats), beside papa's arms holding a sleeping baby with floating z's; the line on top."""
    c.text(scene, "line", "", LIMITS["soloclick.line"])
    c.text(scene, "sheet", "", LIMITS["soloclick.sheet"], required=False)
    for i, k in enumerate(c.entries(scene, "clicks", "", LIMITS["soloclick.clicks"])):
        if not (isinstance(k, dict) and "at" in k):
            c.error(f"clicks[{i}]", 'must be {"at": beat}')


def check_talkwave(scene, c):
    """Talk to it: the name pill wiggles beside the scene's logo spot; keycaps press (keysAt); a voice waveform pill
    pulses (waveAt); spoken words (2 to 4) float up from the waveform and turn into ticked action chips."""
    c.text(scene, "name", "", LIMITS["talkwave.name"])
    for i, k in enumerate(c.entries(scene, "keys", "", LIMITS["talkwave.keys"])):
        if not is_text(k) or len(k) > LIMITS["talkwave.key"]:
            c.error(f"keys[{i}]", f"must be text up to {LIMITS['talkwave.key']} characters")
    for i, w in enumerate(c.entries(scene, "words", "", LIMITS["talkwave.words"])):
        if not isinstance(w, dict):
            c.error(f"words[{i}]", 'must be an object like {"text": "bold the header", "action": "Bold", "at": "c2"}')
            continue
        c.text(w, "text", f"words[{i}].", LIMITS["talkwave.word"])
        c.text(w, "action", f"words[{i}].", LIMITS["talkwave.action"])


def check_sheetsnap(scene, c):
    """The spreadsheet changes: a doodle sheet (title tab) with 3 to 5 rows {name, due, sort, late?}; the header goes
    bold (boldAt), rows slide into sort order (sortAt), late rows' due cells flash red with a LATE tag (redAt)."""
    c.text(scene, "title", "", LIMITS["sheetsnap.title"])
    rows = c.entries(scene, "rows", "", LIMITS["sheetsnap.rows"])
    for i, r in enumerate(rows):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"name": "Client A", "due": "Dec 18", "sort": 2}')
            continue
        c.text(r, "name", f"rows[{i}].", LIMITS["sheetsnap.name"])
        c.text(r, "due", f"rows[{i}].", LIMITS["sheetsnap.due"])
        if not (isinstance(r.get("sort"), int) and not isinstance(r.get("sort"), bool)):
            c.error(f"rows[{i}].sort", "must be a whole number (its place after sorting by due date)")
        if "late" in r and not isinstance(r["late"], bool):
            c.error(f"rows[{i}].late", "must be true or false")
    sorts = [r["sort"] for r in rows if isinstance(r, dict) and isinstance(r.get("sort"), int)]
    if len(sorts) == len(rows) and sorted(sorts) != list(range(1, len(rows) + 1)):
        c.error("rows", "sort must number the rows 1 to N, each once")


def check_calslide(scene, c):
    """The calendar: two day columns (days); the call block (call, callTime) slides from the first day to the second
    (moveAt); a new block (block, blockTime) drops into the first day (blockAt)."""
    days = scene.get("days")
    if not (isinstance(days, list) and len(days) == 2 and all(is_text(d) and len(d) <= LIMITS["calslide.day"] for d in days)):
        c.error("days", f"must be two day labels up to {LIMITS['calslide.day']} characters")
    for k in ("call", "block"):
        c.text(scene, k, "", LIMITS["calslide.text"])
    for k in ("callTime", "blockTime"):
        c.text(scene, k, "", LIMITS["calslide.time"], required=False)


def check_circlehint(scene, c):
    """Show me where: a doodle app window (app) with a menu of 3 to 5 items; a hand-drawn circle loops around the
    target item and an arrow points at it (circleAt); an optional sticker (sticker, stickerAt)."""
    c.text(scene, "app", "", LIMITS["circlehint.app"])
    _line_items(c, scene, "menu", LIMITS["circlehint.menu"], LIMITS["circlehint.item"])
    names = [m.get("text") if isinstance(m, dict) else m for m in scene.get("menu") or []]
    if scene.get("target") not in names:
        c.error("target", "must be one of the menu items")
    c.text(scene, "sticker", "", LIMITS["circlehint.sticker"], required=False)


def check_holdup(scene, c):
    """It pauses first: a confirm card (card) with a countdown ring from count (countAt); a tiny baby hand bumps the
    trackpad and a toast pops (toast, toastAt); optional keycaps press (keys, keysAt)."""
    c.text(scene, "card", "", LIMITS["holdup.card"])
    c.text(scene, "toast", "", LIMITS["holdup.toast"])
    v = scene.get("count", 3)
    if not (isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= LIMITS["holdup.count"]):
        c.error("count", f"must be a whole number from 1 to {LIMITS['holdup.count']}")
    if "keys" in scene:
        for i, k in enumerate(c.entries(scene, "keys", "", LIMITS["holdup.keys"])):
            if not is_text(k) or len(k) > LIMITS["holdup.key"]:
                c.error(f"keys[{i}]", f"must be text up to {LIMITS['holdup.key']} characters")


def check_usagejar(scene, c):
    """The catch: a jar (jar label) fills while a mic listens in silence (mic label); 2 to 4 chips pop in."""
    c.text(scene, "jar", "", LIMITS["usagejar.jar"])
    c.text(scene, "mic", "", LIMITS["usagejar.mic"], required=False)
    _line_items(c, scene, "chips", LIMITS["usagejar.chips"], LIMITS["usagejar.chip"])


# ---------- AI Dad Hack #25 (ep125, Notion connector: a shared family page): askloop, nlinkset, famprompt, pagebuild, shareedit ----------
def check_askloop(scene, c):
    """A POV hook: "POV:" and the line on top; 2 to 5 repeated question bubbles pop in left and right with a growing
    "x2", "x3" badge; at pageAt they get swept aside by one page card (page title); an optional stamp (stampAt)."""
    c.text(scene, "pov", "", LIMITS["askloop.pov"])
    _line_items(c, scene, "asks", LIMITS["askloop.asks"], LIMITS["askloop.ask"])
    c.text(scene, "page", "", LIMITS["askloop.page"])
    c.text(scene, "stamp", "", LIMITS["askloop.stamp"], required=False)


def check_nlinkset(scene, c):
    """Connect once: two app tiles (from, to; names in words, no logos) with a dashed gap; under them a browser bar
    (site) and a breadcrumb of 3 to 6 menu steps that light up in turn; a sign-in button gets tapped (allow, allowAt)
    and a cable draws across the gap (linkAt) with a spark; 0 to 2 chips (the first amber)."""
    for k in ("site", "from", "to"):
        c.text(scene, k, "", LIMITS["nlinkset." + k])
    _line_items(c, scene, "steps", LIMITS["nlinkset.steps"], LIMITS["nlinkset.step"])
    c.text(scene, "allow", "", LIMITS["nlinkset.allow"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["nlinkset.chips"], LIMITS["nlinkset.chip"])


def check_famprompt(scene, c):
    """The prompt from the phone: a tall phone; the + menu sheet slides up with a Connectors row whose switch flips on
    for the connector (toggle, toggleAt) and slides away; the prompt (2 to 7 lines) types into the message box, Send
    (sendAt); a work chip with a spinner (work, workAt); a tip strip at the phone's foot (tip, tipAt); a time tag."""
    c.text(scene, "time", "", LIMITS["famprompt.time"], required=False)
    c.text(scene, "toggle", "", LIMITS["famprompt.toggle"])
    _line_items(c, scene, "prompt", LIMITS["famprompt.prompt"], LIMITS["famprompt.line"])
    c.text(scene, "work", "", LIMITS["famprompt.work"], required=False)
    c.text(scene, "tip", "", LIMITS["famprompt.tip"], required=False)


def check_pagebuild(scene, c):
    """The page Claude made: a doc card with an icon and title (a Sample tag), a table head and 2 to 3 rows {time,
    task, who} that drop in, a checklist head and 2 to 3 chores {text, who} with checkboxes; who is a name tag
    (Papa teal, Mama coral, else amber); a badge (badge, badgeAt) and a sticky note (note, noteAt)."""
    c.text(scene, "icon", "", LIMITS["pagebuild.icon"], required=False)
    c.text(scene, "title", "", LIMITS["pagebuild.title"])
    c.text(scene, "sample", "", LIMITS["pagebuild.sample"], required=False)
    for k in ("tableHead", "listHead"):
        c.text(scene, k, "", LIMITS["pagebuild.head"], required=False)
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["pagebuild.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"time": "7:00 AM", "task": "Bath", "who": "Mama"}')
            continue
        for k in ("time", "task", "who"):
            c.text(r, k, f"rows[{i}].", LIMITS["pagebuild." + k])
    for i, r in enumerate(c.entries(scene, "chores", "", LIMITS["pagebuild.chores"])):
        if not isinstance(r, dict):
            c.error(f"chores[{i}]", 'must be an object like {"text": "Wash bottles", "who": "Papa"}')
            continue
        c.text(r, "text", f"chores[{i}].", LIMITS["pagebuild.chore"])
        c.text(r, "who", f"chores[{i}].", LIMITS["pagebuild.who"])
    c.text(scene, "badge", "", LIMITS["pagebuild.badge"], required=False)
    c.text(scene, "note", "", LIMITS["pagebuild.note"], required=False)


def check_shareedit(scene, c):
    """Share it: a share card where the email types in (emailAt), the permission pill flips to perm (permAt) and Invite
    is tapped (inviteAt); a chip (chip, chipAt); two phones, Papa's and Mama's (drawn as a woman), show the same
    checklist (items, 1 to 3); Mama ticks one item (tick, tickAt) and it ticks on Papa's phone too; then an ask bubble to Claude (ask,
    askAt) and a new row (added, addedAt) slides into both phones."""
    c.text(scene, "email", "", LIMITS["shareedit.email"])
    c.text(scene, "perm", "", LIMITS["shareedit.perm"])
    c.text(scene, "chip", "", LIMITS["shareedit.chip"], required=False)
    _line_items(c, scene, "items", LIMITS["shareedit.items"], LIMITS["shareedit.item"])
    c.text(scene, "tick", "", LIMITS["shareedit.tick"], required=False)
    if "tick" in scene and scene["tick"] not in [x.get("text") if isinstance(x, dict) else x for x in scene.get("items") or []]:
        c.error("tick", "must be one of items (the row Mama ticks)")
    c.text(scene, "ask", "", LIMITS["shareedit.ask"], required=False)
    c.text(scene, "added", "", LIMITS["shareedit.added"], required=False)
    if "added" in scene and "ask" not in scene:
        c.error("added", "needs an ask (the new row comes from asking Claude)")


# ---------- AI Dad Hack #26 (ep126, voice mode as a ten-minute tutor): learnq, waveicon, tutorsay, hushmode, recapflip ----------
def check_learnq(scene, c):
    """A question hook: the question on top (q; its last word coral); 2 to 4 dusty book spines (books) pop onto a shelf
    one by one with a dust puff and a cobweb; a moon rises over them; an optional stamp (stamp, stampAt)."""
    c.text(scene, "q", "", LIMITS["learnq.q"])
    _line_items(c, scene, "books", LIMITS["learnq.books"], LIMITS["learnq.book"])
    c.text(scene, "stamp", "", LIMITS["learnq.stamp"], required=False)


def check_waveicon(scene, c):
    """Which button: a big zoomed message bar with +, a mic and a sound-wave button; a ring circles the mic with its
    label (mic, micAt) and a red cross, then the sound wave with its label (wave, waveAt) and a tap ripple; a voice
    picker card (pick, pickAt) with three voice dots; 0 to 3 chips (chips; the first amber)."""
    c.text(scene, "mic", "", LIMITS["waveicon.mic"])
    c.text(scene, "wave", "", LIMITS["waveicon.wave"])
    c.text(scene, "pick", "", LIMITS["waveicon.pick"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["waveicon.chips"], LIMITS["waveicon.chip"])


def check_tutorsay(scene, c):
    """The spoken ask: a dad avatar with a live voice wave; his words (say, 2 to 6 lines, English) appear in a speech
    bubble line by line; then 2 to 3 lesson cards (ideas) deal in one after another, each followed by a small quiz
    bubble (quiz) from Claude; an optional Sample tag."""
    _line_items(c, scene, "say", LIMITS["tutorsay.say"], LIMITS["tutorsay.line"])
    _line_items(c, scene, "ideas", LIMITS["tutorsay.ideas"], LIMITS["tutorsay.idea"])
    c.text(scene, "quiz", "", LIMITS["tutorsay.quiz"], required=False)
    c.text(scene, "sample", "", LIMITS["tutorsay.sample"], required=False)
    if "ideasAt" in scene and not isinstance(scene["ideasAt"], (int, float, str)):
        c.error("ideasAt", "must be a beat (seconds or a caption anchor)")


def check_hushmode(scene, c):
    """Quiet mode at night: a dim room with a sleeping baby on dad's chest and earphones; a mode switch slides from
    `from` to `to` (switchAt); a big round hold-to-talk button (button) gets pressed at holdAt (a wave runs while held, then
    released); a gear opens a small panel (gearAt) with 0 to 2 rows (gear, e.g. "Voice", "Speed") and a speed slider."""
    c.text(scene, "from", "", LIMITS["hushmode.from"])
    c.text(scene, "to", "", LIMITS["hushmode.to"])
    c.text(scene, "button", "", LIMITS["hushmode.button"])
    if "gear" in scene:
        _line_items(c, scene, "gear", LIMITS["hushmode.gear"], LIMITS["hushmode.gearItem"])


def check_recapflip(scene, c):
    """Voice to text, same chat: 2 to 4 voice transcript bubbles (bubbles) stack up and shrink under a "same chat"
    divider (flipAt); a keyboard bar types the recap prompt (prompt, 2 to 5 lines, sendAt); then a note card (title)
    with 3 to 5 bullets that tick in and an optional chip (chip, chipAt)."""
    _line_items(c, scene, "bubbles", LIMITS["recapflip.bubbles"], LIMITS["recapflip.bubble"])
    _line_items(c, scene, "prompt", LIMITS["recapflip.prompt"], LIMITS["recapflip.line"])
    c.text(scene, "title", "", LIMITS["recapflip.title"], required=False)
    _line_items(c, scene, "bullets", LIMITS["recapflip.bullets"], LIMITS["recapflip.bullet"])
    c.text(scene, "chip", "", LIMITS["recapflip.chip"], required=False)


# ---------- AI Dad Hack #27 (ep127, one WFH day on three Claude tools): grabhand, dayclock, lidrule, planbadge, reviewgate ----------
def check_grabhand(scene, c):
    """A funny baby hook: a phone on a video call (call title, 2 to 4 tiles of names); a tiny hand reaches up from
    below and grabs the phone (grabAt), the phone tips, laugh bursts pop; a speech bubble (bubble, bubbleAt) and an
    optional stamp (stamp, stampAt)."""
    c.text(scene, "call", "", LIMITS["grabhand.call"])
    _line_items(c, scene, "tiles", LIMITS["grabhand.tiles"], LIMITS["grabhand.tile"])
    c.text(scene, "bubble", "", LIMITS["grabhand.bubble"], required=False)
    c.text(scene, "stamp", "", LIMITS["grabhand.stamp"], required=False)


def _clock_hour(text):
    """'7 AM' / '2 PM' / '6:30 PM' -> hour on a 12-hour dial, or None."""
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(AM|PM)", text or "")
    if not m or not 1 <= int(m[1]) <= 12 or (m[2] and int(m[2]) > 59):
        return None
    return int(m[1]) % 12 + (int(m[2] or 0) / 60)


def check_dayclock(scene, c):
    """A workday on a clock: a wall clock whose hand sweeps to each stop; 2 to 4 stop cards {time ("7 AM"), icon, tool,
    line, at} light up in turn beside it; an optional Code-tab task card (task, 2 to 4 lines) types in at taskAt with a
    tag (taskTag)."""
    for i, st in enumerate(c.entries(scene, "stops", "", LIMITS["dayclock.stops"])):
        where = f"stops[{i}]."
        if not isinstance(st, dict):
            c.error(f"stops[{i}]", "must be {\"time\", \"icon\", \"tool\", \"line\", \"at\"}")
            continue
        c.text(st, "time", where, LIMITS["dayclock.time"])
        if is_text(st.get("time")) and _clock_hour(st["time"]) is None:
            c.error(f"{where}time", "must look like '7 AM' or '6:30 PM'")
        c.text(st, "icon", where, LIMITS["dayclock.icon"])
        c.text(st, "tool", where, LIMITS["dayclock.tool"])
        c.text(st, "line", where, LIMITS["dayclock.line"], required=False)
    if "task" in scene:
        _line_items(c, scene, "task", LIMITS["dayclock.task"], LIMITS["dayclock.taskLine"])
    c.text(scene, "taskTag", "", LIMITS["dayclock.taskTag"], required=False)


def check_lidrule(scene, c):
    """Where it runs: two panels, left (your computer: an open laptop with a glowing ON light and a plug) and right (the
    cloud: a cloud with a spinner over a laptop); each {title, sub, tools: 1 to 2 chips}. At closeAt the right laptop's
    lid closes while the cloud keeps spinning; an optional rule strip (rule, ruleAt)."""
    for side in ("left", "right"):
        node = scene.get(side)
        if not isinstance(node, dict):
            c.error(side, "must be {\"title\", \"sub\", \"tools\"}")
            continue
        c.text(node, "title", side + ".", LIMITS["lidrule.title"])
        c.text(node, "sub", side + ".", LIMITS["lidrule.sub"], required=False)
        for i, tool in enumerate(c.entries(node, "tools", side + ".", LIMITS["lidrule.tools"])):
            if not is_text(tool) or len(tool) > LIMITS["lidrule.tool"]:
                c.error(f"{side}.tools[{i}]", f"must be text up to {LIMITS['lidrule.tool']} characters")
    c.text(scene, "rule", "", LIMITS["lidrule.rule"], required=False)


def check_planbadge(scene, c):
    """Which plan: a ticket card with 2 to 4 rows {tool, plans, at} that slide in, each with a plan pill; a crossed tag
    (cross, crossAt, e.g. "Free") gets a coral strike drawn through it; an optional note strip (note, noteAt)."""
    c.text(scene, "title", "", LIMITS["planbadge.title"], required=False)
    for i, row in enumerate(c.entries(scene, "rows", "", LIMITS["planbadge.rows"])):
        if not isinstance(row, dict):
            c.error(f"rows[{i}]", "must be {\"tool\", \"plans\", \"at\"}")
            continue
        c.text(row, "tool", f"rows[{i}].", LIMITS["planbadge.tool"])
        c.text(row, "plans", f"rows[{i}].", LIMITS["planbadge.plans"])
    c.text(scene, "cross", "", LIMITS["planbadge.cross"], required=False)
    c.text(scene, "note", "", LIMITS["planbadge.note"], required=False)


def check_reviewgate(scene, c):
    """Claude drafts, you review: the head line on top; 2 to 3 gates {from, act, at}: a draft card slides up to a dad
    with a magnifier, a review bar fills, the action button (act) is pressed and a green check lands; an optional chip
    (chip, chipAt)."""
    c.text(scene, "head", "", LIMITS["reviewgate.head"])
    for i, g in enumerate(c.entries(scene, "gates", "", LIMITS["reviewgate.gates"])):
        if not isinstance(g, dict):
            c.error(f"gates[{i}]", "must be {\"from\", \"act\", \"at\"}")
            continue
        c.text(g, "from", f"gates[{i}].", LIMITS["reviewgate.from"])
        c.text(g, "act", f"gates[{i}].", LIMITS["reviewgate.act"])
    c.text(scene, "chip", "", LIMITS["reviewgate.chip"], required=False)


# ---------- AI Dad Hack #28 (ep128, Claude memory: kitchen rules once, tomorrow's ulam every night): retypestack, remembernote, nightask, memtopics, memoff ----------
def check_retypestack(scene, c):
    """A myth hook: the head line on top; a chat column where the same long message (msg) lands again each night, one
    row per night label (nights, 2 to 4, strings or {"text", "at"}); a coral stamp slams across the pile (stamp,
    stampAt)."""
    c.text(scene, "head", "", LIMITS["retypestack.head"])
    c.text(scene, "msg", "", LIMITS["retypestack.msg"])
    _line_items(c, scene, "nights", LIMITS["retypestack.nights"], LIMITS["retypestack.night"])
    c.text(scene, "stamp", "", LIMITS["retypestack.stamp"], required=False)


def check_remembernote(scene, c):
    """Tell Claude once: a message box where the prompt types line by line (prompt, 2 to 4 lines) and sends; a memory
    notebook (topic) whose rule rows {icon, text, at} are written in with a green check each; 1 to 2 chips under it."""
    _line_items(c, scene, "prompt", LIMITS["remembernote.prompt"], LIMITS["remembernote.line"])
    c.text(scene, "topic", "", LIMITS["remembernote.topic"])
    for i, r in enumerate(c.entries(scene, "rules", "", LIMITS["remembernote.rules"])):
        if not isinstance(r, dict):
            c.error(f"rules[{i}]", "must be {\"icon\", \"text\", \"at\"}")
            continue
        c.text(r, "icon", f"rules[{i}].", LIMITS["remembernote.icon"])
        c.text(r, "text", f"rules[{i}].", LIMITS["remembernote.rule"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["remembernote.chips"], LIMITS["remembernote.chip"])


def check_nightask(scene, c):
    """Every night, one line: a night window (moon, stars) over a new-chat box (tag) where the prompt types (prompt, 1 to
    3 lines) and sends; a plan card (title) whose meal rows {meal, dish, at} slide in; green check pills {text, at} (checks)
    and an optional note strip (note, noteAt)."""
    _line_items(c, scene, "prompt", LIMITS["nightask.prompt"], LIMITS["nightask.line"])
    c.text(scene, "tag", "", LIMITS["nightask.tag"], required=False)
    c.text(scene, "title", "", LIMITS["nightask.title"])
    for i, m in enumerate(c.entries(scene, "meals", "", LIMITS["nightask.meals"])):
        if not isinstance(m, dict):
            c.error(f"meals[{i}]", "must be {\"meal\", \"dish\", \"at\"}")
            continue
        c.text(m, "meal", f"meals[{i}].", LIMITS["nightask.meal"])
        c.text(m, "dish", f"meals[{i}].", LIMITS["nightask.dish"])
    if "checks" in scene:
        _line_items(c, scene, "checks", LIMITS["nightask.checks"], LIMITS["nightask.check"])
    c.text(scene, "note", "", LIMITS["nightask.note"], required=False)


def check_memtopics(scene, c):
    """Where memory lives: path pills with arrows (path, 2 to 4, strings or {"text", "at"}); a Topics list (topics); at
    openAt the first topic lights and its card slides in with lines (lines), an edit pencil that wiggles (editAt) and a
    Delete button; a chat bubble (say, sayAt) and one line (strike, an index into lines) gets struck through after it."""
    _line_items(c, scene, "path", LIMITS["memtopics.path"], LIMITS["memtopics.step"])
    _line_items(c, scene, "topics", LIMITS["memtopics.topics"], LIMITS["memtopics.topic"])
    _line_items(c, scene, "lines", LIMITS["memtopics.lines"], LIMITS["memtopics.line"])
    c.text(scene, "say", "", LIMITS["memtopics.say"], required=False)
    st = scene.get("strike")
    if st is not None and (not isinstance(st, int) or isinstance(st, bool) or not 0 <= st < len(scene.get("lines") or [])):
        c.error("strike", "must be the index of one of lines")


def check_memoff(scene, c):
    """What memory skips, and one chat without it: the head line; a card of rows {icon, text, tag, at} (nots, 2 to 3; tag
    like "default" or "never"); a "+" sheet with an optional More row (more) and a switch row (switch) that flips off at
    switchAt; an optional tip strip (tip, tipAt)."""
    c.text(scene, "head", "", LIMITS["memoff.head"])
    for i, r in enumerate(c.entries(scene, "nots", "", LIMITS["memoff.nots"])):
        if not isinstance(r, dict):
            c.error(f"nots[{i}]", "must be {\"icon\", \"text\", \"tag\", \"at\"}")
            continue
        c.text(r, "icon", f"nots[{i}].", LIMITS["memoff.icon"])
        c.text(r, "text", f"nots[{i}].", LIMITS["memoff.text"])
        c.text(r, "tag", f"nots[{i}].", LIMITS["memoff.tag"], required=False)
    c.text(scene, "switch", "", LIMITS["memoff.switch"])
    c.text(scene, "more", "", LIMITS["memoff.more"], required=False)
    c.text(scene, "tip", "", LIMITS["memoff.tip"], required=False)


# ---------- AI Dad Hack #29 (ep129, Claude dictation in Tagalog: tomorrow's errands, split for two): tlclaim, langpick, kyramic, hatilist, micwave ----------
def check_tlclaim(scene, c):
    """A bold-number hook: the head line on top; a big number counts up (from, big) over its unit; a chat input box where
    the dictated words (words, 2 to 6, strings or {"text", "at"}) drop in one by one beside a pulsing mic; an optional
    coral stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["tlclaim.head"])
    c.text(scene, "big", "", LIMITS["tlclaim.big"])
    c.text(scene, "from", "", LIMITS["tlclaim.from"], required=False)
    c.text(scene, "unit", "", LIMITS["tlclaim.unit"])
    _line_items(c, scene, "words", LIMITS["tlclaim.words"], LIMITS["tlclaim.word"])
    c.text(scene, "stamp", "", LIMITS["tlclaim.stamp"], required=False)


def check_langpick(scene, c):
    """Set the language: path pills with arrows (path, 2 to 4, strings or {"text", "at"}); a settings list card (under,
    its small heading) with language rows (langs); a teal highlight glides down to langs[pick] at pickAt, it gets a check
    and an optional tag (tag, e.g. "Beta"); an optional chip under the card (chip, chipAt)."""
    _line_items(c, scene, "path", LIMITS["langpick.path"], LIMITS["langpick.step"])
    c.text(scene, "under", "", LIMITS["langpick.under"], required=False)
    _line_items(c, scene, "langs", LIMITS["langpick.langs"], LIMITS["langpick.lang"])
    pk = scene.get("pick")
    if not isinstance(pk, int) or isinstance(pk, bool) or not 0 < pk < len(scene.get("langs") or []):
        c.error("pick", "must be the index of one of langs, not the first")
    c.text(scene, "tag", "", LIMITS["langpick.tag"], required=False)
    c.text(scene, "chip", "", LIMITS["langpick.chip"], required=False)


def check_kyramic(scene, c):
    """Dictation with the baby on one arm: a doodle arm holding a bundled baby girl with a bow (baby, her name tag); a
    message field (tag) where the dictated lines write in one after another while the mic pulses; a "read it first"
    magnifier and chip (check, checkAt) and the send arrow (sendAt)."""
    c.text(scene, "tag", "", LIMITS["kyramic.tag"], required=False)
    c.text(scene, "baby", "", LIMITS["kyramic.baby"], required=False)
    _line_items(c, scene, "lines", LIMITS["kyramic.lines"], LIMITS["kyramic.line"])
    c.text(scene, "check", "", LIMITS["kyramic.check"], required=False)


def check_hatilist(scene, c):
    """The reply as a split to-do list: a card (title) with two columns headed by a man (left) and a woman (right); rows
    {side: "left" | "right", time, text, at} drop into their column with a box that ticks; an optional share strip with
    a screenshot flash (share, shareAt)."""
    c.text(scene, "title", "", LIMITS["hatilist.title"])
    c.text(scene, "left", "", LIMITS["hatilist.side"])
    c.text(scene, "right", "", LIMITS["hatilist.side"])
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["hatilist.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", "must be {\"side\", \"time\", \"text\", \"at\"}")
            continue
        if r.get("side") not in ("left", "right"):
            c.error(f"rows[{i}].side", "must be \"left\" or \"right\"")
        c.text(r, "time", f"rows[{i}].", LIMITS["hatilist.time"], required=False)
        c.text(r, "text", f"rows[{i}].", LIMITS["hatilist.text"])
    rows = [r for r in scene.get("rows") or [] if isinstance(r, dict)]
    for side in ("left", "right"):
        if sum(r.get("side") == side for r in rows) > 4:
            c.error("rows", f"at most 4 rows on the {side} side (the card would run into the captions)")
    c.text(scene, "share", "", LIMITS["hatilist.share"], required=False)


def check_micwave(scene, c):
    """Mic vs sound wave: two cards side by side; the left a mic button (mic), the right a sound-wave button whose bars
    pulse (wave, in at waveAt); each {title, text, chip}; an optional amber note under both (note, noteAt)."""
    for key in ("mic", "wave"):
        v = scene.get(key)
        if not isinstance(v, dict):
            c.error(key, "must be {\"title\", \"text\", \"chip\"}")
            continue
        c.text(v, "title", f"{key}.", LIMITS["micwave.title"])
        c.text(v, "text", f"{key}.", LIMITS["micwave.text"])
        c.text(v, "chip", f"{key}.", LIMITS["micwave.chip"], required=False)
    c.text(scene, "note", "", LIMITS["micwave.note"], required=False)


# ---------- AI Dad Hack #30 (ep130, Claude Docs: the family's Christmas messages, one doc with a tab each): tabdoc, gcflood, docprompt, tabfill, linkshare ----------
def _int_in(c, scene, key, limits):
    v = scene.get(key)
    low, high = limits
    if not (isinstance(v, int) and not isinstance(v, bool) and low <= v <= high):
        c.error(key, f"must be a whole number from {low} to {high}")


def check_tabdoc(scene, c):
    """Result first: the head line on top; a doc card (title) with a parol swinging on its corner and a tab strip; at each
    tab's beat (tabs, 2 to 4 {"name", "text", "at"}) the tab lights teal and its message writes in as a quote signed
    with the name; an optional coral stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["tabdoc.head"])
    c.text(scene, "title", "", LIMITS["tabdoc.title"])
    for i, x in enumerate(c.entries(scene, "tabs", "", LIMITS["tabdoc.tabs"])):
        if not isinstance(x, dict):
            c.error(f"tabs[{i}]", 'must be {"name", "text", "at"}')
            continue
        c.text(x, "name", f"tabs[{i}].", LIMITS["tabdoc.name"])
        c.text(x, "text", f"tabs[{i}].", LIMITS["tabdoc.text"])
    c.text(scene, "stamp", "", LIMITS["tabdoc.stamp"], required=False)


GC_LOOKS = ("lola", "lolo", "woman", "man")


def check_gcflood(scene, c):
    """The family group chat: a phone (title) where the family's messages pop in (msgs, 2 to 4 {"from", "look": lola,
    lolo, woman or man, "text", "at"}); at spamAt grey spam bubbles (spam) push them up and out of view; at backAt the
    chat scrolls back down; at shotAt screenshot flashes (shots, a count) tick a counter; an optional amber chip."""
    c.text(scene, "title", "", LIMITS["gcflood.title"])
    for i, x in enumerate(c.entries(scene, "msgs", "", LIMITS["gcflood.msgs"])):
        if not isinstance(x, dict):
            c.error(f"msgs[{i}]", 'must be {"from", "look", "text", "at"}')
            continue
        c.text(x, "from", f"msgs[{i}].", LIMITS["gcflood.from"])
        c.text(x, "text", f"msgs[{i}].", LIMITS["gcflood.text"])
        if x.get("look") not in GC_LOOKS:
            c.error(f"msgs[{i}].look", f"must be one of {list(GC_LOOKS)}")
    _line_items(c, scene, "spam", LIMITS["gcflood.spam"], LIMITS["gcflood.spamtext"])
    if "shots" in scene:
        _int_in(c, scene, "shots", LIMITS["gcflood.shots"])
    c.text(scene, "chip", "", LIMITS["gcflood.chip"], required=False)


def check_docprompt(scene, c):
    """The ask: a phone; + is tapped, the Camera / Photos / Files sheet opens and Photos lights, the screenshots (shots, a
    count; up to 5 thumbnails and a +N) fly into the tray; the prompt (2 to 5 lines) writes into the composer; the send
    arrow (sendAt); then Claude's question card with its questions (asks, optional, askAt)."""
    _int_in(c, scene, "shots", LIMITS["docprompt.shots"])
    _line_items(c, scene, "prompt", LIMITS["docprompt.prompt"], LIMITS["docprompt.line"])
    if "asks" in scene:
        _line_items(c, scene, "asks", LIMITS["docprompt.asks"], LIMITS["docprompt.ask"])


def check_tabfill(scene, c):
    """The doc Claude drafts: a doc card (title) with a tab strip; at each tab's beat (tabs, 2 to 4 {"name", "lines": 1
    to 2, "at"}) the tab lights and its lines write in; Claude's comment bubble in the margin (comment, commentAt); a
    magnifier glides over the text and an amber chip pops (check, checkAt); a where chip (where, whereAt)."""
    c.text(scene, "title", "", LIMITS["tabfill.title"])
    for i, x in enumerate(c.entries(scene, "tabs", "", LIMITS["tabfill.tabs"])):
        if not isinstance(x, dict):
            c.error(f"tabs[{i}]", 'must be {"name", "lines", "at"}')
            continue
        c.text(x, "name", f"tabs[{i}].", LIMITS["tabfill.name"])
        _line_items(c, x, "lines", LIMITS["tabfill.lines"], LIMITS["tabfill.line"])
    c.text(scene, "comment", "", LIMITS["tabfill.comment"], required=False)
    c.text(scene, "check", "", LIMITS["tabfill.check"], required=False)
    c.text(scene, "where", "", LIMITS["tabfill.where"], required=False)


def check_linkshare(scene, c):
    """Where you can share: a phone card (app: {"title", "rows": 2 to 3 {"text", "ok"}}, rows tick or cross) and a
    browser card (web: {"title", "opts": 2 to 3, "pick"}) whose Share button is tapped and a highlight glides to
    opts[pick] at pickAt; a link chip (link, linkAt); note chips under both (notes, 1 to 3, strings or {"text", "at"})."""
    app, web = scene.get("app"), scene.get("web")
    if not isinstance(app, dict):
        c.error("app", 'must be {"title", "rows"}')
    else:
        c.text(app, "title", "app.", LIMITS["linkshare.title"])
        for i, r in enumerate(c.entries(app, "rows", "app.", LIMITS["linkshare.rows"])):
            if not isinstance(r, dict) or not isinstance(r.get("ok"), bool):
                c.error(f"app.rows[{i}]", 'must be {"text", "ok": true or false}')
                continue
            c.text(r, "text", f"app.rows[{i}].", LIMITS["linkshare.row"])
    if not isinstance(web, dict):
        c.error("web", 'must be {"title", "opts", "pick"}')
    else:
        c.text(web, "title", "web.", LIMITS["linkshare.title"])
        _line_items(c, web, "opts", LIMITS["linkshare.opts"], LIMITS["linkshare.opt"])
        pk = web.get("pick")
        if not (isinstance(pk, int) and not isinstance(pk, bool) and 0 <= pk < len(web.get("opts") or [])):
            c.error("web.pick", "must be the index of one of web.opts")
    c.text(scene, "link", "", LIMITS["linkshare.link"], required=False)
    if "notes" in scene:
        _line_items(c, scene, "notes", LIMITS["linkshare.notes"], LIMITS["linkshare.note"])


# ---------- AI Dad Hack #31 (ep131, quick write in the Claude desktop app: hold a key, talk, the client reply lands): qwcold, qwswitch, qwkeyhold, qwspeak, qwrules ----------
def check_qwcold(scene, c):
    """A "watch this" cold open: the head line; a laptop (window title win, an optional to line) next to a forearm
    cradling a swaddled baby girl (baby, her name tag); a keycap (key) that goes down at holdAt and up at relAt while a
    listening pill and sound rings pulse; then the reply (lines, 1 to 3) writes into the laptop; an optional stamp."""
    c.text(scene, "head", "", LIMITS["qwcold.head"])
    c.text(scene, "win", "", LIMITS["qwcold.win"])
    c.text(scene, "to", "", LIMITS["qwcold.to"], required=False)
    _line_items(c, scene, "lines", LIMITS["qwcold.lines"], LIMITS["qwcold.line"])
    c.text(scene, "key", "", LIMITS["qwcold.key"])
    c.text(scene, "baby", "", LIMITS["qwcold.baby"], required=False)
    c.text(scene, "stamp", "", LIMITS["qwcold.stamp"], required=False)


def check_qwswitch(scene, c):
    """Turn it on: settings path pills (path, 2 to 4) pop one by one; a settings card (title) whose rows (1 to 3
    {"text", "sub", "at"}) flip their toggle on at their beat; amber chips under the card (chips, optional, strings or
    {"text", "at"})."""
    _line_items(c, scene, "path", LIMITS["qwswitch.path"], LIMITS["qwswitch.step"])
    c.text(scene, "title", "", LIMITS["qwswitch.title"], required=False)
    for i, x in enumerate(c.entries(scene, "rows", "", LIMITS["qwswitch.rows"])):
        if not isinstance(x, dict):
            c.error(f"rows[{i}]", 'must be {"text", "sub", "at"}')
            continue
        c.text(x, "text", f"rows[{i}].", LIMITS["qwswitch.text"])
        c.text(x, "sub", f"rows[{i}].", LIMITS["qwswitch.sub"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["qwswitch.chips"], LIMITS["qwswitch.chip"])


def check_qwkeyhold(scene, c):
    """Hold, talk, let go: a text field (field, its label) that a pointer clicks; keycaps (keys, 1 to 2 {"key", "os"});
    at holdAt the first key goes down, sound rings pulse and the spoken words (said) write into a speech bubble; at relAt
    the key comes up, a strike draws through the part you took back (strike, must be inside said), and the cleaned-up
    text (out) writes into the field; an optional chip (chip, chipAt)."""
    c.text(scene, "field", "", LIMITS["qwkeyhold.field"])
    c.text(scene, "said", "", LIMITS["qwkeyhold.said"])
    c.text(scene, "strike", "", LIMITS["qwkeyhold.strike"], required=False)
    if is_text(scene.get("strike")) and is_text(scene.get("said")) and scene["strike"] not in scene["said"]:
        c.error("strike", "must be a part of said")
    c.text(scene, "out", "", LIMITS["qwkeyhold.out"])
    for i, x in enumerate(c.entries(scene, "keys", "", LIMITS["qwkeyhold.keys"])):
        if not isinstance(x, dict):
            c.error(f"keys[{i}]", 'must be {"key", "os"}')
            continue
        c.text(x, "key", f"keys[{i}].", LIMITS["qwkeyhold.key"])
        c.text(x, "os", f"keys[{i}].", LIMITS["qwkeyhold.os"])
    c.text(scene, "chip", "", LIMITS["qwkeyhold.chip"], required=False)


def check_qwspeak(scene, c):
    """The second shortcut: a draft (doc, 2 to 3 lines) whose text is selected (a highlight sweeps it at selAt); keycaps
    (keys, 1 to 3) go down together at holdAt with sound rings and an alt line for the other OS (alt); the spoken ask
    writes into a mic bubble; a Claude preview card (card, 1 to 3 lines) writes in at cardAt; an amber note (note, noteAt)."""
    _line_items(c, scene, "doc", LIMITS["qwspeak.doc"], LIMITS["qwspeak.line"])
    _line_items(c, scene, "keys", LIMITS["qwspeak.keys"], LIMITS["qwspeak.key"])
    c.text(scene, "alt", "", LIMITS["qwspeak.alt"], required=False)
    c.text(scene, "ask", "", LIMITS["qwspeak.ask"])
    _line_items(c, scene, "card", LIMITS["qwspeak.card"], LIMITS["qwspeak.line"])
    c.text(scene, "note", "", LIMITS["qwspeak.note"], required=False)


def check_qwrules(scene, c):
    """The rules: the head line; rule cards (rules, 2 to 4 {"icon", "text", "ok", "at"}) slide in with a green check or a
    coral cross (a cross shakes); the first rule's icon pulses sound rings; an Esc keycap pops with its line (esc, escAt)."""
    c.text(scene, "head", "", LIMITS["qwrules.head"])
    for i, x in enumerate(c.entries(scene, "rules", "", LIMITS["qwrules.rules"])):
        if not isinstance(x, dict) or not isinstance(x.get("ok"), bool):
            c.error(f"rules[{i}]", 'must be {"icon", "text", "ok": true or false, "at"}')
            continue
        c.text(x, "icon", f"rules[{i}].", LIMITS["qwrules.icon"])
        c.text(x, "text", f"rules[{i}].", LIMITS["qwrules.text"])
    c.text(scene, "esc", "", LIMITS["qwrules.esc"], required=False)


# ---------- AI Dad Hack #32 (ep132, Claude on CarPlay: the client concern talked through in traffic, a doc, the grocery list): cpjam, cpdash, cpask, cpdoc, cppark ----------
def check_cpjam(scene, c):
    """A bold-claim hook in traffic at dusk: the head line; a road card with a jam of doodle cars whose tail lights glow
    and a ticking clock chip (clock); the client's bubble (client, clientAt) pops over Papa's car; a "0 typed" chip
    (typed, typedAt); a car screen with a Claude tile and a voice wave (screen, screenAt); an optional stamp."""
    c.text(scene, "head", "", LIMITS["cpjam.head"])
    c.text(scene, "clock", "", LIMITS["cpjam.clock"], required=False)
    c.text(scene, "client", "", LIMITS["cpjam.client"])
    c.text(scene, "typed", "", LIMITS["cpjam.typed"], required=False)
    c.text(scene, "screen", "", LIMITS["cpjam.screen"])
    c.text(scene, "stamp", "", LIMITS["cpjam.stamp"], required=False)


def check_cpdash(scene, c):
    """What you need: requirement chips (needs, 2 to 4, strings or {"text", "at"}) pop in a row; a greyed dashed info
    chip (no, noAt); then an original doodle dashboard (dashAt) with app tiles, one named (tile), and a gear letter lit
    (gear, e.g. "P"); a finger taps the named tile at tapAt; an amber note (note, noteAt)."""
    _line_items(c, scene, "needs", LIMITS["cpdash.needs"], LIMITS["cpdash.need"])
    c.text(scene, "no", "", LIMITS["cpdash.no"], required=False)
    c.text(scene, "tile", "", LIMITS["cpdash.tile"])
    c.text(scene, "gear", "", LIMITS["cpdash.gear"], required=False)
    c.text(scene, "note", "", LIMITS["cpdash.note"], required=False)


def check_cpask(scene, c):
    """Talk it through while driving: a windshield with the road and a steering wheel held by two hands; a voice wave
    pulses while Papa's lines (said, 1 to 3) pop as bubbles; the client's concern card (client, clientAt); Claude's one
    short question (reply, replyAt); a "what to check first" card (title) whose rows (1 to 3) tick in."""
    _line_items(c, scene, "said", LIMITS["cpask.said"], LIMITS["cpask.line"])
    c.text(scene, "client", "", LIMITS["cpask.client"], required=False)
    c.text(scene, "reply", "", LIMITS["cpask.reply"])
    c.text(scene, "title", "", LIMITS["cpask.title"], required=False)
    if "rows" in scene:
        _line_items(c, scene, "rows", LIMITS["cpask.rows"], LIMITS["cpask.row"])


def check_cpdoc(scene, c):
    """Claude makes the doc while you keep talking: the spoken ask (ask); a doc page (title) whose action-plan rows
    (plan, 2 to 4) and draft-reply lines (reply, 1 to 2) write in while a "still talking" voice pill (wave) pulses; an
    amber plan chip (chip, chipAt); an optional grocery card (list {"title", "from", "items": 2 to 5, "at"}) slides
    over and its items light up one by one as they are read aloud."""
    c.text(scene, "ask", "", LIMITS["cpdoc.ask"])
    c.text(scene, "title", "", LIMITS["cpdoc.title"])
    _line_items(c, scene, "plan", LIMITS["cpdoc.plan"], LIMITS["cpdoc.line"])
    if "reply" in scene:
        _line_items(c, scene, "reply", LIMITS["cpdoc.reply"], LIMITS["cpdoc.line"])
    c.text(scene, "wave", "", LIMITS["cpdoc.wave"], required=False)
    c.text(scene, "chip", "", LIMITS["cpdoc.chip"], required=False)
    if "list" in scene:
        lst = scene["list"]
        if not isinstance(lst, dict):
            c.error("list", 'must be {"title", "from", "items", "at"}')
        else:
            c.text(lst, "title", "list.", LIMITS["cpdoc.list.title"])
            c.text(lst, "from", "list.", LIMITS["cpdoc.list.from"], required=False)
            _line_items(c, lst, "items", LIMITS["cpdoc.list.items"], LIMITS["cpdoc.list.item"])


def check_cppark(scene, c):
    """The rule, then parked: a red traffic light and a phone in a hand behind a coral no-sign (rule, law); at parkAt the
    gear slides to P and lights, the phone shows the same chat (chat) with the doc card (doc); a Reviewed tick (check,
    checkAt) and a send button (send); at homeAt a home card with the baby girl (home)."""
    c.text(scene, "rule", "", LIMITS["cppark.rule"])
    c.text(scene, "law", "", LIMITS["cppark.law"], required=False)
    c.text(scene, "chat", "", LIMITS["cppark.chat"], required=False)
    c.text(scene, "doc", "", LIMITS["cppark.doc"])
    c.text(scene, "check", "", LIMITS["cppark.check"])
    c.text(scene, "send", "", LIMITS["cppark.send"], required=False)
    c.text(scene, "home", "", LIMITS["cppark.home"], required=False)


# ---------- AI Dad Hack #33 (ep133, "Scam ba 'to?": screenshot the parcel text, ask Claude for the red flags): scamq, shotguard, redask, flagpins, antiscam ----------
def check_scamq(scene, c):
    """A question hook at night: the head line; a dark phone with the time (time) where an invented text drops in
    (sender, text, link: obviously fake); a sleepy thumb drifts toward the link and freezes; the question (ask, askAt)
    pops with a bobbing "?"; an optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["scamq.head"])
    c.text(scene, "time", "", LIMITS["scamq.time"], required=False)
    c.text(scene, "sender", "", LIMITS["scamq.sender"])
    c.text(scene, "text", "", LIMITS["scamq.text"])
    c.text(scene, "link", "", LIMITS["scamq.link"])
    c.text(scene, "ask", "", LIMITS["scamq.ask"])
    c.text(scene, "stamp", "", LIMITS["scamq.stamp"], required=False)


def check_shotguard(scene, c):
    """Screenshot, don't tap: the rule line; a phone with the text (text, link); a no-sign lands on the link (noAt); the
    side button presses and a flash (shotAt) turns the screen into a screenshot card that slides right; on it a black
    bar slides over each detail to cover (cover, 2 to 3, strings or {"text", "at"}) and ticks; an amber note."""
    c.text(scene, "rule", "", LIMITS["shotguard.rule"])
    c.text(scene, "text", "", LIMITS["shotguard.text"])
    c.text(scene, "link", "", LIMITS["shotguard.link"])
    _line_items(c, scene, "cover", LIMITS["shotguard.cover"], LIMITS["shotguard.item"])
    c.text(scene, "note", "", LIMITS["shotguard.note"], required=False)


def check_redask(scene, c):
    """Send it to Claude: a Claude chat on a phone; + is tapped and a menu (menu, 2 to 4) slides up; a finger taps the
    picked row (pick, pickAt); the screenshot thumbnail lands in the composer; the prompt lines (prompt, 2 to 6) type in
    one after another; the send arrow pulses (sendAt); an amber plan chip (chip, chipAt)."""
    _line_items(c, scene, "menu", LIMITS["redask.menu"], LIMITS["redask.item"])
    c.text(scene, "pick", "", LIMITS["redask.pick"])
    _line_items(c, scene, "prompt", LIMITS["redask.prompt"], LIMITS["redask.line"])
    c.text(scene, "chip", "", LIMITS["redask.chip"], required=False)


def check_flagpins(scene, c):
    """The reply as red flags: a "sample reply" tag (tag); the screenshot card (sender, text, link) a magnifier glides
    over; numbered red pins pop on it while flag cards (flags, 2 to 4) pop beside it; at verifyAt the flags fold away
    and a verify card's rows (verify, 1 to 3) tick in; an amber warning banner (warn, warnAt) with a struck yes/no."""
    c.text(scene, "tag", "", LIMITS["flagpins.tag"], required=False)
    c.text(scene, "sender", "", LIMITS["flagpins.sender"], required=False)
    c.text(scene, "text", "", LIMITS["flagpins.text"])
    c.text(scene, "link", "", LIMITS["flagpins.link"])
    _line_items(c, scene, "flags", LIMITS["flagpins.flags"], LIMITS["flagpins.flag"])
    _line_items(c, scene, "verify", LIMITS["flagpins.verify"], LIMITS["flagpins.vline"])
    c.text(scene, "warn", "", LIMITS["flagpins.warn"])


def check_antiscam(scene, c):
    """Where to report: two path cards (paths, exactly 2, each {"q", "a", "sub", "at"}) drop in one under the other with
    an arrow from the question to the answer; a keypad display dials the number digit by digit (dial, dialAt) and rings
    pulse around a phone icon; an optional note (note, noteAt)."""
    paths = scene.get("paths")
    lo, hi = LIMITS["antiscam.paths"]
    if not isinstance(paths, list) or not lo <= len(paths) <= hi:
        c.error("paths", f"must be a list of {lo} path cards")
    else:
        for i, p in enumerate(paths):
            if not isinstance(p, dict):
                c.error(f"paths[{i}]", 'must be {"q", "a", "sub", "at"}')
                continue
            c.text(p, "q", f"paths[{i}].", LIMITS["antiscam.q"])
            c.text(p, "a", f"paths[{i}].", LIMITS["antiscam.a"])
            c.text(p, "sub", f"paths[{i}].", LIMITS["antiscam.sub"], required=False)
    c.text(scene, "dial", "", LIMITS["antiscam.dial"])
    c.text(scene, "note", "", LIMITS["antiscam.note"], required=False)


# ---------- AI Dad Hack #34 (ep134, the 9 PM client contract: one PDF, a summary with page numbers): ctrfirst, pdfpick, clauseask, pagecite, askclient ----------
def _page_rows(c, scene, key, limits, text_limit, page_limit):
    """Rows of {"text", "page", "at"}: a short line and its page chip."""
    for i, item in enumerate(c.entries(scene, key, "", limits)):
        if not isinstance(item, dict):
            c.error(f"{key}[{i}]", 'must be {"text", "page", "at"}')
            continue
        c.text(item, "text", f"{key}[{i}].", text_limit)
        c.text(item, "page", f"{key}[{i}].", page_limit)


def check_ctrfirst(scene, c):
    """A result-first hook: the head line; a thick PDF stack (doc, pages) riffles its sheets; an arrow pops; a summary
    card's rows (rows, 3 to 4, {"text", "page", "at"}) pop in one by one, each with a teal page chip; an optional stamp."""
    c.text(scene, "head", "", LIMITS["ctrfirst.head"])
    c.text(scene, "doc", "", LIMITS["ctrfirst.doc"])
    c.text(scene, "pages", "", LIMITS["ctrfirst.pages"], required=False)
    _page_rows(c, scene, "rows", LIMITS["ctrfirst.rows"], LIMITS["ctrfirst.row"], LIMITS["ctrfirst.page"])
    c.text(scene, "stamp", "", LIMITS["ctrfirst.stamp"], required=False)


def check_pdfpick(scene, c):
    """Attach the PDF: a Claude chat on a phone; a finger taps + and a bottom sheet (menu, 2 to 4) slides up; the finger
    taps the picked row (pick, pickAt); a PDF file card (file, size) flies into the composer; a note card (note, 1 to 2
    lines, noteAt) and an amber plan chip (chip, chipAt)."""
    _line_items(c, scene, "menu", LIMITS["pdfpick.menu"], LIMITS["pdfpick.item"])
    c.text(scene, "pick", "", LIMITS["pdfpick.pick"])
    c.text(scene, "file", "", LIMITS["pdfpick.file"])
    c.text(scene, "size", "", LIMITS["pdfpick.size"], required=False)
    c.text(scene, "chip", "", LIMITS["pdfpick.chip"], required=False)
    if "note" in scene:
        _line_items(c, scene, "note", LIMITS["pdfpick.note"], LIMITS["pdfpick.nline"])


def check_clauseask(scene, c):
    """The prompt: a wide composer with the attached file (file) where the prompt lines (prompt, 3 to 6) type in; below,
    gray checklist tiles (tags, 3 to 5, {"icon", "text", "at"}) flip teal with a tick at their beats; send pulses (sendAt)."""
    c.text(scene, "file", "", LIMITS["clauseask.file"], required=False)
    _line_items(c, scene, "prompt", LIMITS["clauseask.prompt"], LIMITS["clauseask.line"])
    _icon_items(c, scene, "tags", LIMITS["clauseask.tags"], "text", LIMITS["clauseask.tag"], LIMITS["clauseask.icon"])


def check_pagecite(scene, c):
    """Check the page: a sample-reply card (tag) with rows (rows, 2 to 3, {"text", "page", "at"}); a finger taps one
    row's page chip (open, a row index; openAt); a PDF page slides in ("Page N of ...", of) and a highlighter sweeps the
    clause (clause); an amber tip (tip, tipAt)."""
    c.text(scene, "tag", "", LIMITS["pagecite.tag"], required=False)
    _page_rows(c, scene, "rows", LIMITS["pagecite.rows"], LIMITS["pagecite.row"], LIMITS["pagecite.page"])
    rows = scene.get("rows") if isinstance(scene.get("rows"), list) else []
    op = scene.get("open", len(rows) - 1)
    if not isinstance(op, int) or isinstance(op, bool) or not 0 <= op < max(1, len(rows)):
        c.error("open", "must be the index of one of the rows")
    c.text(scene, "of", "", LIMITS["pagecite.of"], required=False)
    c.text(scene, "clause", "", LIMITS["pagecite.clause"])
    c.text(scene, "tip", "", LIMITS["pagecite.tip"], required=False)


def check_askclient(scene, c):
    """Before you sign: the head line; an email card (to) whose question lines (qs, 2 to 3) pop with "?" bullets; the
    send button (send, sendAt) pulses and a paper plane flies off; warning banners (warns, 1 to 2) pop below."""
    c.text(scene, "head", "", LIMITS["askclient.head"])
    c.text(scene, "to", "", LIMITS["askclient.to"], required=False)
    _line_items(c, scene, "qs", LIMITS["askclient.qs"], LIMITS["askclient.q"])
    c.text(scene, "send", "", LIMITS["askclient.send"], required=False)
    _line_items(c, scene, "warns", LIMITS["askclient.warns"], LIMITS["askclient.warn"])


# ---------- AI Dad Hack #35 (ep135, palengke run with voice mode as a hands-free checklist): plkq, plkwave, plkplan, plkstall, plkleft ----------
def check_plkq(scene, c):
    """The question hook with the result on screen: the head question; a palengke checklist card (title) whose rows
    (rows, 3 to 5, {"text", "done", "at"}) pop in, done rows ticked and struck through; a coral "still missing" line
    (left, leftAt) and an optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["plkq.head"])
    c.text(scene, "title", "", LIMITS["plkq.title"], required=False)
    for i, item in enumerate(c.entries(scene, "rows", "", LIMITS["plkq.rows"])):
        if not isinstance(item, dict):
            c.error(f"rows[{i}]", 'must be {"text", "done": true or false, "at"}')
            continue
        c.text(item, "text", f"rows[{i}].", LIMITS["plkq.row"])
        if "done" in item and not isinstance(item["done"], bool):
            c.error(f"rows[{i}].done", "must be true or false")
    c.text(scene, "left", "", LIMITS["plkq.left"])
    c.text(scene, "stamp", "", LIMITS["plkq.stamp"], required=False)


def check_plkwave(scene, c):
    """Mic vs sound wave: a phone's message box with the mic and the sound wave icon; a finger taps the sound wave
    (tapAt) and it grows into a pulsing voice orb; two label cards (labels, exactly 2: the mic first, then the sound
    wave); an optional amber plan chip (chip, chipAt) and a note (note, noteAt)."""
    _line_items(c, scene, "labels", LIMITS["plkwave.labels"], LIMITS["plkwave.label"])
    c.text(scene, "chip", "", LIMITS["plkwave.chip"], required=False)
    c.text(scene, "note", "", LIMITS["plkwave.note"], required=False)


def check_plkplan(scene, c):
    """Tonight's plan: a moon tag (tag); a dad speech bubble where the spoken prompt (prompt, 3 to 5 lines) types in;
    a Claude list card (title) whose items (items, 4 to 8, {"icon", "text", "at"}) pop in two columns; a sample label."""
    c.text(scene, "tag", "", LIMITS["plkplan.tag"], required=False)
    _line_items(c, scene, "prompt", LIMITS["plkplan.prompt"], LIMITS["plkplan.line"])
    c.text(scene, "title", "", LIMITS["plkplan.title"], required=False)
    _icon_items(c, scene, "items", LIMITS["plkplan.items"], "text", LIMITS["plkplan.item"], LIMITS["plkplan.icon"])
    c.text(scene, "sample", "", LIMITS["plkplan.sample"], required=False)


def check_plkstall(scene, c):
    """At the stall: the head line; a striped palengke awning over a basket; for each pick (picks, 2 to 3,
    {"icon", "text", "say", "at"}) a speech bubble pops with what dad says, the item drops into the basket and its row on
    the side list ticks; Claude's reply bubble (reply, replyAt); an amber tip (tip, tipAt)."""
    c.text(scene, "head", "", LIMITS["plkstall.head"], required=False)
    for i, item in enumerate(c.entries(scene, "picks", "", LIMITS["plkstall.picks"])):
        if not isinstance(item, dict):
            c.error(f"picks[{i}]", 'must be {"icon", "text", "say", "at"}')
            continue
        c.text(item, "text", f"picks[{i}].", LIMITS["plkstall.text"])
        c.text(item, "say", f"picks[{i}].", LIMITS["plkstall.say"])
        c.text(item, "icon", f"picks[{i}].", LIMITS["plkstall.icon"], required=False)
    c.text(scene, "reply", "", LIMITS["plkstall.reply"])
    c.text(scene, "tip", "", LIMITS["plkstall.tip"], required=False)


def check_plkleft(scene, c):
    """Before you leave: the head line; a voice-to-text switch flips (switchAt); the question (ask) types into the
    message box; a reply card (title) pops the missing items (missing, 1 to 3) in coral; warning banners (warns, 1 to 2)."""
    c.text(scene, "head", "", LIMITS["plkleft.head"], required=False)
    c.text(scene, "ask", "", LIMITS["plkleft.ask"])
    c.text(scene, "title", "", LIMITS["plkleft.title"], required=False)
    _line_items(c, scene, "missing", LIMITS["plkleft.missing"], LIMITS["plkleft.item"])
    _line_items(c, scene, "warns", LIMITS["plkleft.warns"], LIMITS["plkleft.warn"])

# ---------- AI Dad Hack #36 (ep136, client work with a connector, a plugin and skills): kpq, kpconn, kpplug, kpslash, kpdocx ----------
def check_kpq(scene, c):
    """The question hook with the result on screen: the head question; a client email card (from, subject, ask); an
    arrow; three result tiles (outs, exactly 3 {"icon", "text", "at"}) that pop in; an optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["kpq.head"])
    c.text(scene, "from", "", LIMITS["kpq.from"], required=False)
    c.text(scene, "subject", "", LIMITS["kpq.subject"])
    c.text(scene, "ask", "", LIMITS["kpq.ask"], required=False)
    _icon_items(c, scene, "outs", LIMITS["kpq.outs"], "text", LIMITS["kpq.out"], LIMITS["kpq.icon"])
    c.text(scene, "stamp", "", LIMITS["kpq.stamp"], required=False)


def check_kpconn(scene, c):
    """The connector: a Claude chat panel whose + menu opens on Connectors and the app's toggle slides on (toggleAt); a
    definition card (def); a wire draws from Claude to the app; the prompt types into a speech bubble (prompt, 1 to 3)."""
    c.text(scene, "def", "", LIMITS["kpconn.def"])
    c.text(scene, "app", "", LIMITS["kpconn.app"], required=False)
    _line_items(c, scene, "prompt", LIMITS["kpconn.prompt"], LIMITS["kpconn.line"])


def check_kpplug(scene, c):
    """The plugin: a Plugins page card (name, by, desc) whose Add button is pressed (addAt); a box opens and the plugin's
    skills fly out as chips (skills, 2 to 4); a definition banner (def, defAt)."""
    c.text(scene, "name", "", LIMITS["kpplug.name"])
    c.text(scene, "by", "", LIMITS["kpplug.by"], required=False)
    c.text(scene, "desc", "", LIMITS["kpplug.desc"], required=False)
    _line_items(c, scene, "skills", LIMITS["kpplug.skills"], LIMITS["kpplug.skill"])
    c.text(scene, "def", "", LIMITS["kpplug.def"])


def check_kpslash(scene, c):
    """The skill: a definition card (def); "/" types into the message box and a skills menu (menu, 2 to 3) pops, the first
    is picked (pickAt); the prompt types in (prompt, 1 to 3); an options card (title, options: exactly 2 {"name", "pro",
    "con", "at"}) with a sample label."""
    c.text(scene, "def", "", LIMITS["kpslash.def"])
    if "menu" in scene:
        _line_items(c, scene, "menu", LIMITS["kpslash.menu"], LIMITS["kpslash.item"])
    _line_items(c, scene, "prompt", LIMITS["kpslash.prompt"], LIMITS["kpslash.line"])
    c.text(scene, "title", "", LIMITS["kpslash.title"], required=False)
    for i, o in enumerate(c.entries(scene, "options", "", LIMITS["kpslash.options"])):
        if not isinstance(o, dict):
            c.error(f"options[{i}]", 'must be {"name", "pro", "con", "at"}')
            continue
        c.text(o, "name", f"options[{i}].", LIMITS["kpslash.oname"])
        c.text(o, "pro", f"options[{i}].", LIMITS["kpslash.pro"])
        c.text(o, "con", f"options[{i}].", LIMITS["kpslash.con"])
    c.text(scene, "sample", "", LIMITS["kpslash.sample"], required=False)


def check_kpdocx(scene, c):
    """The Word file: the prompt types into a speech bubble (prompt, 1 to 2); a document page (file) whose sections
    (sections, 3 to 4) fill in one by one; review checks (checks, 2 to 3) tick on the right; an optional setting note."""
    _line_items(c, scene, "prompt", LIMITS["kpdocx.prompt"], LIMITS["kpdocx.line"])
    c.text(scene, "file", "", LIMITS["kpdocx.file"], required=False)
    _line_items(c, scene, "sections", LIMITS["kpdocx.sections"], LIMITS["kpdocx.section"])
    _line_items(c, scene, "checks", LIMITS["kpdocx.checks"], LIMITS["kpdocx.check"])
    c.text(scene, "note", "", LIMITS["kpdocx.note"], required=False)


# ---------- AI Dad Hack #37 (ep137, a Claude Project as a nightly study shelf): pjq, pjshelf, pjrules, pjnight, pjcarry ----------
def check_pjq(scene, c):
    """The question hook with the result on screen: the head question; a project card (title) whose files (files, 2 to
    3) pop in with an instructions row; a Claude quiz bubble (q, qAt); a green answer chip (ok, okAt); an optional stamp."""
    c.text(scene, "head", "", LIMITS["pjq.head"])
    c.text(scene, "title", "", LIMITS["pjq.title"], required=False)
    _line_items(c, scene, "files", LIMITS["pjq.files"], LIMITS["pjq.file"])
    c.text(scene, "q", "", LIMITS["pjq.q"])
    c.text(scene, "ok", "", LIMITS["pjq.ok"], required=False)
    c.text(scene, "stamp", "", LIMITS["pjq.stamp"], required=False)


def check_pjshelf(scene, c):
    """What a project is: a big folder (title) whose three slots (items, exactly 3 {"icon", "text", "at"}) drop in; a
    definition banner (def, defAt); an optional plan chip (chip, chipAt); a setup path (steps, 2 to 4) that lights step by step."""
    c.text(scene, "title", "", LIMITS["pjshelf.title"], required=False)
    _icon_items(c, scene, "items", LIMITS["pjshelf.items"], "text", LIMITS["pjshelf.item"], LIMITS["pjshelf.icon"])
    c.text(scene, "def", "", LIMITS["pjshelf.def"])
    c.text(scene, "chip", "", LIMITS["pjshelf.chip"], required=False)
    _line_items(c, scene, "steps", LIMITS["pjshelf.steps"], LIMITS["pjshelf.step"])


def check_pjrules(scene, c):
    """The project instructions: a "Set project instructions" card (title) whose lines (lines, 2 to 5) type in; the save
    button (save) is pressed at saveAt; a green toast (toast, toastAt)."""
    c.text(scene, "title", "", LIMITS["pjrules.title"], required=False)
    _line_items(c, scene, "lines", LIMITS["pjrules.lines"], LIMITS["pjrules.line"])
    c.text(scene, "save", "", LIMITS["pjrules.save"], required=False)
    c.text(scene, "toast", "", LIMITS["pjrules.toast"], required=False)


def check_pjnight(scene, c):
    """Every night in the app: a phone (title) with a night clock (time); "+ New chat" pulses (newAt); the one-line message
    (msg) types at msgAt; Claude's reply (reply, 1 to 3 lines) pops at replyAt with a sample label; a check note (note,
    noteAt) and an optional plan chip (chip, chipAt)."""
    c.text(scene, "title", "", LIMITS["pjnight.title"], required=False)
    c.text(scene, "time", "", LIMITS["pjnight.time"], required=False)
    c.text(scene, "msg", "", LIMITS["pjnight.msg"])
    _line_items(c, scene, "reply", LIMITS["pjnight.reply"], LIMITS["pjnight.rline"])
    c.text(scene, "sample", "", LIMITS["pjnight.sample"], required=False)
    c.text(scene, "note", "", LIMITS["pjnight.note"], required=False)
    c.text(scene, "chip", "", LIMITS["pjnight.chip"], required=False)


def check_pjcarry(scene, c):
    """Chats don't see each other: the rule banner (rule); two chat cards (labels, exactly 2) with a wall and a red X
    between (wallAt); a wrong-answers list (title, wrong: 2 to 3) that drops into the project files tray (tray) at dropAt;
    an optional tip (tip, tipAt)."""
    c.text(scene, "rule", "", LIMITS["pjcarry.rule"])
    if "labels" in scene:
        _line_items(c, scene, "labels", LIMITS["pjcarry.labels"], LIMITS["pjcarry.label"])
    c.text(scene, "title", "", LIMITS["pjcarry.title"], required=False)
    _line_items(c, scene, "wrong", LIMITS["pjcarry.wrong"], LIMITS["pjcarry.item"])
    c.text(scene, "tray", "", LIMITS["pjcarry.tray"], required=False)
    c.text(scene, "tip", "", LIMITS["pjcarry.tip"], required=False)



# ---------- AI Dad Hack #38 (ep138, Christmas leftovers: photo + web search -> a 3-day menu with official sources): tiraq, tirasnap, tiraask, tiramenu, tirarules ----------
def _tira_rows(c, scene, key, limits, tag_limit, dish_limit):
    for i, item in enumerate(c.entries(scene, key, "", limits)):
        if not isinstance(item, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"day": "Dec 26", "dish": "Lechon paksiw"}')
            continue
        c.text(item, "day", f"{key}[{i}].", tag_limit)
        c.text(item, "dish", f"{key}[{i}].", dish_limit)


def check_tiraq(scene, c):
    """The question hook with the result on screen: the head question; a table strip whose food icons (foods, 3 to 5)
    drop on; a menu card (title) whose day rows (days, 2 to 3 texts) pop in with a link chip each; a sources chip; a stamp."""
    c.text(scene, "head", "", LIMITS["tiraq.head"])
    _line_items(c, scene, "foods", LIMITS["tiraq.foods"], LIMITS["tiraq.food"])
    c.text(scene, "title", "", LIMITS["tiraq.title"], required=False)
    _line_items(c, scene, "days", LIMITS["tiraq.days"], LIMITS["tiraq.day"])
    c.text(scene, "chip", "", LIMITS["tiraq.chip"], required=False)
    c.text(scene, "stamp", "", LIMITS["tiraq.stamp"], required=False)


def check_tirasnap(scene, c):
    """The photo and the web search switch: a phone viewfinder over the food icons (foods, 3 to 6) with a shutter flash at
    snapAt; the app path (steps, 2 to 4) lights under the phone; a web search toggle card (toggle) flips on at toggleAt;
    where the switch is (paths, 1 to 2) at pathsAt; an optional dashed note (note, noteAt)."""
    _line_items(c, scene, "foods", LIMITS["tirasnap.foods"], LIMITS["tirasnap.food"])
    _line_items(c, scene, "steps", LIMITS["tirasnap.steps"], LIMITS["tirasnap.step"])
    c.text(scene, "toggle", "", LIMITS["tirasnap.toggle"], required=False)
    _line_items(c, scene, "paths", LIMITS["tirasnap.paths"], LIMITS["tirasnap.path"])
    c.text(scene, "note", "", LIMITS["tirasnap.note"], required=False)


def check_tiraask(scene, c):
    """The prompt going in: a composer with the attached photo (photo label); the prompt lines (lines, 2 to 4) type in; the
    send button pulses at sendAt; a "searching" pill (search) with a turning magnifier at searchAt."""
    c.text(scene, "photo", "", LIMITS["tiraask.photo"], required=False)
    if "foods" in scene:
        _line_items(c, scene, "foods", (2, 4), 4)
    _line_items(c, scene, "lines", LIMITS["tiraask.lines"], LIMITS["tiraask.line"])
    c.text(scene, "search", "", LIMITS["tiraask.search"], required=False)


def check_tiramenu(scene, c):
    """The reply: a Claude card (sample label) whose day rows (days, 2 to 3 {"day", "dish"}) sweep in with a citation chip
    each; a source link card (link, ltitle) that a finger taps at tapAt; a dashed check note (note, noteAt)."""
    _tira_rows(c, scene, "days", LIMITS["tiramenu.days"], LIMITS["tiramenu.dtag"], LIMITS["tiramenu.dish"])
    c.text(scene, "sample", "", LIMITS["tiramenu.sample"], required=False)
    c.text(scene, "link", "", LIMITS["tiramenu.link"])
    c.text(scene, "ltitle", "", LIMITS["tiramenu.ltitle"], required=False)
    c.text(scene, "note", "", LIMITS["tiramenu.note"], required=False)


def check_tirarules(scene, c):
    """The sourced rules: the head; exactly three tiles (rules: {"kind": "clock" | "cal" | "temp", "big", "sub", "at"})
    whose clock hand sweeps, calendar counts up or thermometer fills at their beat; a tip banner (tip, tipAt); a source chip
    (src, srcAt)."""
    c.text(scene, "head", "", LIMITS["tirarules.head"])
    for i, item in enumerate(c.entries(scene, "rules", "", LIMITS["tirarules.rules"])):
        if not isinstance(item, dict) or item.get("kind") not in ("clock", "cal", "temp"):
            c.error(f"rules[{i}]", 'must be an object like {"kind": "clock", "big": "2 hrs", "sub": "sa ref"} (kind clock, cal or temp)')
            continue
        c.text(item, "big", f"rules[{i}].", LIMITS["tirarules.big"])
        c.text(item, "sub", f"rules[{i}].", LIMITS["tirarules.sub"], required=False)
    c.text(scene, "tip", "", LIMITS["tirarules.tip"], required=False)
    c.text(scene, "src", "", LIMITS["tirarules.src"], required=False)



# ---------- AI Dad Hack #39 (ep139, night shift set up from one chat: Claude app + the phone's own apps): phxq, phxapps, phxalarm, phxcards, phxtips ----------
def check_phxq(scene, c):
    """The question hook with the result on screen: the head question; a night lock screen (time) whose notification cards
    (cards, 2 to 3 {"icon", "title", "sub", "at"}) pop in; an optional Claude bubble with the one ask (ask, askAt); a stamp."""
    c.text(scene, "head", "", LIMITS["phxq.head"])
    c.text(scene, "time", "", LIMITS["phxq.time"], required=False)
    for i, item in enumerate(c.entries(scene, "cards", "", LIMITS["phxq.cards"])):
        if not isinstance(item, dict):
            c.error(f"cards[{i}]", 'must be an object like {"icon": "⏰", "title": "1:55 AM", "sub": "Shift ko na"}')
            continue
        c.text(item, "icon", f"cards[{i}].", LIMITS["phxq.icon"])
        c.text(item, "title", f"cards[{i}].", LIMITS["phxq.title"])
        c.text(item, "sub", f"cards[{i}].", LIMITS["phxq.sub"], required=False)
    c.text(scene, "ask", "", LIMITS["phxq.ask"], required=False)
    c.text(scene, "stamp", "", LIMITS["phxq.stamp"], required=False)


def check_phxapps(scene, c):
    """Which phone apps Claude reaches: a Claude hub (title) with four app tiles (apps, exactly 4 {"icon", "name", "tag",
    "at"}) whose links draw to the hub; a plan chip (chip, chipAt); a permission sheet (perm, permAt) whose "Allow once"
    button a finger taps at tapAt."""
    c.text(scene, "title", "", LIMITS["phxapps.title"], required=False)
    for i, item in enumerate(c.entries(scene, "apps", "", LIMITS["phxapps.apps"])):
        if not isinstance(item, dict):
            c.error(f"apps[{i}]", 'must be an object like {"icon": "⏰", "name": "Clock", "tag": "Android"}')
            continue
        c.text(item, "icon", f"apps[{i}].", LIMITS["phxapps.icon"])
        c.text(item, "name", f"apps[{i}].", LIMITS["phxapps.name"])
        c.text(item, "tag", f"apps[{i}].", LIMITS["phxapps.tag"], required=False)
    c.text(scene, "chip", "", LIMITS["phxapps.chip"], required=False)
    c.text(scene, "perm", "", LIMITS["phxapps.perm"], required=False)


def check_phxalarm(scene, c):
    """The first ask and the alarm it makes: a composer whose prompt lines (lines, 1 to 3) type in; send pulses at sendAt;
    an alarm card (time, label) rises at alarmAt, its switch flips on and its bell rings; per-phone badges (paths, 1 to 2)."""
    _line_items(c, scene, "lines", LIMITS["phxalarm.lines"], LIMITS["phxalarm.line"])
    c.text(scene, "time", "", LIMITS["phxalarm.time"])
    c.text(scene, "label", "", LIMITS["phxalarm.label"], required=False)
    if "paths" in scene:
        _line_items(c, scene, "paths", LIMITS["phxalarm.paths"], LIMITS["phxalarm.path"])


def check_phxcards(scene, c):
    """Two more asks in the same chat and their action cards: a calendar event card (event: {"ask", "date", "time",
    "title", "at"}) whose Save turns green at saveAt; a message draft card (msg: {"ask", "app", "to", "lines", "at"}) whose
    open button a finger taps at openAt; a note (note, noteAt)."""
    ev, msg = scene.get("event"), scene.get("msg")
    if not isinstance(ev, dict):
        c.error("event", 'must be an object like {"ask": "...", "date": "Tomorrow", "time": "10:00 AM", "title": "Client call"}')
    else:
        c.text(ev, "ask", "event.", LIMITS["phxcards.ask"], required=False)
        c.text(ev, "date", "event.", LIMITS["phxcards.date"])
        c.text(ev, "time", "event.", LIMITS["phxcards.etime"])
        c.text(ev, "title", "event.", LIMITS["phxcards.etitle"])
    if not isinstance(msg, dict):
        c.error("msg", 'must be an object like {"ask": "...", "app": "WhatsApp", "to": "Misis", "lines": ["..."]}')
    else:
        c.text(msg, "ask", "msg.", LIMITS["phxcards.ask"], required=False)
        c.text(msg, "app", "msg.", LIMITS["phxcards.app"])
        c.text(msg, "to", "msg.", LIMITS["phxcards.to"], required=False)
        _line_items(c, msg, "lines", LIMITS["phxcards.lines"], LIMITS["phxcards.mline"])
    c.text(scene, "note", "", LIMITS["phxcards.note"], required=False)


def check_phxtips(scene, c):
    """The rules that make it work: the head; exactly three tip tiles (tips: {"icon", "big", "sub", "at"}) that pop at their
    beat; a settings bar with a turning gear whose paths (paths, 1 to 2) slide in."""
    c.text(scene, "head", "", LIMITS["phxtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["phxtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "🕐", "big": "AM o PM", "sub": "laging sabihin"}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["phxtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["phxtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["phxtips.sub"], required=False)
    if "paths" in scene:
        _line_items(c, scene, "paths", LIMITS["phxtips.paths"], LIMITS["phxtips.path"])


# ---------- AI Dad Hack #40 (ep140, January baby budget in Claude Sheets: one prompt, formulas, red if over, a nightly line): bshq, bshask, bshgrid, bshnight, bshtips ----------
def _bsh_rows(c, scene, key, lim_rows, lim_name, lim_cell, cells):
    """rows: lim_rows objects {"name", <cells...>, "over": bool}; each cell value a short string like "₱450"."""
    for i, item in enumerate(c.entries(scene, key, "", lim_rows)):
        if not isinstance(item, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"name": "Diapers", ' + ", ".join(f'"{k}": "₱450"' for k in cells) + "}")
            continue
        c.text(item, "name", f"{key}[{i}].", lim_name)
        for k in cells:
            c.text(item, k, f"{key}[{i}].", lim_cell)
        if "over" in item and not isinstance(item["over"], bool):
            c.error(f"{key}[{i}].over", "must be true or false")


def check_bshq(scene, c):
    """The question hook with the result on screen: the head question; a phone-sized sheet (title, tag) whose category rows
    (rows, 3 to 4 {"name", "left", "over", "at"}) land with their Left value, an over-budget row flashing red; a mini pie;
    an optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["bshq.head"])
    c.text(scene, "title", "", LIMITS["bshq.title"], required=False)
    c.text(scene, "tag", "", LIMITS["bshq.tag"], required=False)
    _bsh_rows(c, scene, "rows", LIMITS["bshq.rows"], LIMITS["bshq.name"], LIMITS["bshq.left"], ("left",))
    c.text(scene, "stamp", "", LIMITS["bshq.stamp"], required=False)


def check_bshask(scene, c):
    """The one prompt: a Claude composer whose prompt lines (lines, 1 to 5) type in and send; a sheet artifact card (card)
    slides in at cardAt; plan chips (chips, 1 to 3) pop in turn."""
    _line_items(c, scene, "lines", LIMITS["bshask.lines"], LIMITS["bshask.line"])
    c.text(scene, "card", "", LIMITS["bshask.card"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["bshask.chips"], LIMITS["bshask.chip"])


def check_bshgrid(scene, c):
    """The sheet Claude builds: a spreadsheet (title, tag) with three value columns (cols, exactly 3) and category rows
    (rows, 3 to 4 {"name", "budget", "spent", "left", "over", "at"}) that land outlined; a formula bar (formula, formulaAt);
    over-budget rows turn red with a rule tag (rule, ruleAt); a pie chart draws at pieAt."""
    c.text(scene, "title", "", LIMITS["bshgrid.title"], required=False)
    c.text(scene, "tag", "", LIMITS["bshgrid.tag"], required=False)
    _line_items(c, scene, "cols", LIMITS["bshgrid.cols"], LIMITS["bshgrid.col"])
    _bsh_rows(c, scene, "rows", LIMITS["bshgrid.rows"], LIMITS["bshgrid.name"], LIMITS["bshgrid.cell"], ("budget", "spent", "left"))
    c.text(scene, "formula", "", LIMITS["bshgrid.formula"], required=False)
    c.text(scene, "rule", "", LIMITS["bshgrid.rule"], required=False)


def check_bshnight(scene, c):
    """The nightly line: a night window (time) and a chat bubble whose ask (ask) types in; the sheet row (row: {"name",
    "spent", "spentTo", "left", "leftTo"}) updates at editAt, the edited cells outlined; an "updated" card with Undo (card)
    that a finger taps at undoAt; an optional note (note, noteAt)."""
    c.text(scene, "time", "", LIMITS["bshnight.time"], required=False)
    c.text(scene, "ask", "", LIMITS["bshnight.ask"])
    row = scene.get("row")
    if not isinstance(row, dict):
        c.error("row", 'must be an object like {"name": "Diapers", "spent": "₱1,550", "spentTo": "₱2,000", "left": "₱450", "leftTo": "₱0"}')
    else:
        c.text(row, "name", "row.", LIMITS["bshnight.name"])
        for k in ("spent", "spentTo", "left", "leftTo"):
            c.text(row, k, "row.", LIMITS["bshnight.cell"])
    c.text(scene, "card", "", LIMITS["bshnight.card"], required=False)
    c.text(scene, "note", "", LIMITS["bshnight.note"], required=False)


def check_bshtips(scene, c):
    """Where to find, share and check it: the head; exactly three tip cards (tips: {"icon", "big", "sub", "at"}) that flip
    in; an optional amber warning strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["bshtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["bshtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "📂", "big": "Artifacts", "sub": "nandoon ang sheet"}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["bshtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["bshtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["bshtips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["bshtips.warn"], required=False)


# ---------- AI Dad Hack #46 (ep146, "Ano'ng ulam bukas?": Claude makes a small ref-check ulam tool as an artifact on the Free plan): ulmq, ulmset, ulmask, ulmtool, ulmtips ----------
def check_ulmq(scene, c):
    """The question hook with the result on screen: the head question; a phone-app card (box, tag) with a pan header
    whose ingredient buttons (rows) slide in; from markAt each button fills teal and gets its check in turn, 0.3 s
    apart; the result banner (result) pops 0.2 s after the last; an optional chip (chip) and stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["ulmq.head"])
    c.text(scene, "box", "", LIMITS["ulmq.box"], required=False)
    c.text(scene, "tag", "", LIMITS["ulmq.tag"], required=False)
    _line_items(c, scene, "rows", LIMITS["ulmq.rows"], LIMITS["ulmq.row"])
    c.text(scene, "result", "", LIMITS["ulmq.result"])
    c.text(scene, "chip", "", LIMITS["ulmq.chip"], required=False)
    c.text(scene, "stamp", "", LIMITS["ulmq.stamp"], required=False)


def check_ulmset(scene, c):
    """The one setting: a settings card (url) with a section title (sect) and one setting row (name, sub) whose switch
    the finger flips on at onAt; chips pop after it (chips)."""
    c.text(scene, "url", "", LIMITS["ulmset.url"], required=False)
    c.text(scene, "sect", "", LIMITS["ulmset.sect"], required=False)
    c.text(scene, "name", "", LIMITS["ulmset.name"])
    c.text(scene, "sub", "", LIMITS["ulmset.sub"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["ulmset.chips"], LIMITS["ulmset.chip"])


def check_ulmask(scene, c):
    """The prompt and the artifact: a composer whose prompt lines (lines) type in turn and send; at artAt an artifact
    panel (title, tag) slides in from the right with a mini app whose buttons (rows) pop in a grid; an optional note
    strip (note) at noteAt."""
    _line_items(c, scene, "lines", LIMITS["ulmask.lines"], LIMITS["ulmask.line"])
    c.text(scene, "title", "", LIMITS["ulmask.title"], required=False)
    c.text(scene, "tag", "", LIMITS["ulmask.tag"], required=False)
    _line_items(c, scene, "rows", LIMITS["ulmask.rows"], LIMITS["ulmask.row"])
    c.text(scene, "note", "", LIMITS["ulmask.note"], required=False)


def check_ulmtool(scene, c):
    """Using the tool: a phone frame (title, tag) with a grid of ingredient buttons (items) the finger taps in turn;
    at resAt the result panel lists what you can cook (okHead, ok) and what to buy (buyHead, buy)."""
    c.text(scene, "title", "", LIMITS["ulmtool.title"], required=False)
    c.text(scene, "tag", "", LIMITS["ulmtool.tag"], required=False)
    _line_items(c, scene, "items", LIMITS["ulmtool.items"], LIMITS["ulmtool.item"])
    c.text(scene, "okHead", "", LIMITS["ulmtool.okHead"], required=False)
    _line_items(c, scene, "ok", LIMITS["ulmtool.ok"], LIMITS["ulmtool.okItem"])
    c.text(scene, "buyHead", "", LIMITS["ulmtool.buyHead"], required=False)
    if "buy" in scene:
        _line_items(c, scene, "buy", LIMITS["ulmtool.buy"], LIMITS["ulmtool.buyItem"])


def check_ulmtips(scene, c):
    """Three reminders on a fridge door: the head; exactly three notes (tips: {"icon", "big", "sub", "at"}) that drop
    onto the door, each pinned by a round magnet; an optional amber warning strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["ulmtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["ulmtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "🧊", "big": "Thaw sa ref", "sub": "..."}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["ulmtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["ulmtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["ulmtips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["ulmtips.warn"], required=False)


# ---------- AI Dad Hack #45 (ep145, a free night class: the Claude Academy plugin teaches one lesson a part at a time in the Claude app): acdq, acdadd, acdask, acdstep, acdtips ----------
ACD_WHO = ("claude", "me")


def check_acdq(scene, c):
    """The question hook with the result on screen: the head question; a night-class card (box, tag) with a moon
    header whose lesson rows (rows) slide in; from markAt each row's round check fills teal in turn while the progress
    bar under the rows fills; a timer chip (chip); an optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["acdq.head"])
    c.text(scene, "box", "", LIMITS["acdq.box"], required=False)
    c.text(scene, "tag", "", LIMITS["acdq.tag"], required=False)
    _line_items(c, scene, "rows", LIMITS["acdq.rows"], LIMITS["acdq.row"])
    c.text(scene, "chip", "", LIMITS["acdq.chip"], required=False)
    c.text(scene, "stamp", "", LIMITS["acdq.stamp"], required=False)


def check_acdadd(scene, c):
    """The one-time add: a browser card (url) whose search box types the query; a plugin tile (name, by) pops at
    tileAt; the finger taps its button (btn) at addAt and it turns into the done label (done); chips pop after it."""
    c.text(scene, "url", "", LIMITS["acdadd.url"], required=False)
    c.text(scene, "query", "", LIMITS["acdadd.query"])
    c.text(scene, "name", "", LIMITS["acdadd.name"])
    c.text(scene, "by", "", LIMITS["acdadd.by"], required=False)
    c.text(scene, "btn", "", LIMITS["acdadd.btn"], required=False)
    c.text(scene, "done", "", LIMITS["acdadd.done"], required=False)
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["acdadd.chips"], LIMITS["acdadd.chip"])


def check_acdask(scene, c):
    """The prompt and the course: a phone composer whose prompt lines (lines) type in turn and send; at listAt a
    course card (title, tag) whose lesson rows (lessons) land one by one; at linkAt the finger taps the link chip (link)."""
    _line_items(c, scene, "lines", LIMITS["acdask.lines"], LIMITS["acdask.line"])
    c.text(scene, "title", "", LIMITS["acdask.title"], required=False)
    c.text(scene, "tag", "", LIMITS["acdask.tag"], required=False)
    _line_items(c, scene, "lessons", LIMITS["acdask.lessons"], LIMITS["acdask.lesson"])
    c.text(scene, "link", "", LIMITS["acdask.link"], required=False)


def check_acdstep(scene, c):
    """One part at a time: a lesson chat whose turns (turns: {"who": "claude" or "me", "text", "at"}) pop in; your
    turns type; a progress pill (prog, 1 to 2 labels) flips to its second label at progAt; an optional link card
    (link, linkSub) slides up at linkAt."""
    for i, t in enumerate(c.entries(scene, "turns", "", LIMITS["acdstep.turns"])):
        if not isinstance(t, dict):
            c.error(f"turns[{i}]", 'must be an object like {"who": "claude", "text": "Part 1: ...", "at": "c0+1"}')
            continue
        if t.get("who") not in ACD_WHO:
            c.error(f"turns[{i}].who", f"must be one of {', '.join(ACD_WHO)}")
        c.text(t, "text", f"turns[{i}].", LIMITS["acdstep.text"])
    if "prog" in scene:
        _line_items(c, scene, "prog", LIMITS["acdstep.prog"], LIMITS["acdstep.progItem"])
    c.text(scene, "tag", "", LIMITS["acdstep.tag"], required=False)
    c.text(scene, "link", "", LIMITS["acdstep.link"], required=False)
    c.text(scene, "linkSub", "", LIMITS["acdstep.linkSub"], required=False)


def check_acdtips(scene, c):
    """Three reminders: the head; exactly three binder cards (tips: {"icon", "big", "sub", "at"}) that slide in from
    the left on a ring binder, each with a colored index tab; an optional amber warning strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["acdtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["acdtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "🔤", "big": "English", "sub": "..."}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["acdtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["acdtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["acdtips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["acdtips.warn"], required=False)


# ---------- AI Dad Hack #44 (ep144, year-end client inbox: the Gmail connector finds unreplied client emails, replies sent only after Allow once): inbq, inblink, inbask, inbsend, inbtips ----------
def _inb_rows(c, scene, typ, keys):
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS[f"{typ}.rows"])):
        if not isinstance(r, dict):
            c.error(f"rows[{i}]", 'must be an object like {"who": "Ana", "what": "final logo files", "at": "c1"}')
            continue
        for k, req in keys:
            c.text(r, k, f"rows[{i}].", LIMITS[f"{typ}.{k}"], required=req)


def check_inbq(scene, c):
    """The question hook with the result on screen: the head question; a mail inbox card (box, tag) whose client rows
    (rows: {"who", "what", "at"}) slide in; at markAt each row gets its green reply mark (mark), one after another; an
    optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["inbq.head"])
    c.text(scene, "box", "", LIMITS["inbq.box"], required=False)
    c.text(scene, "tag", "", LIMITS["inbq.tag"], required=False)
    _inb_rows(c, scene, "inbq", [("who", True), ("what", True)])
    c.text(scene, "mark", "", LIMITS["inbq.mark"], required=False)
    c.text(scene, "stamp", "", LIMITS["inbq.stamp"], required=False)


def check_inblink(scene, c):
    """The one-time connect and the safety switch: a browser bar (url) over three chevron steps (steps) that light up
    in turn; then a phone + sheet rises at sheetAt with the connector row (app) whose switch flips on at toggleAt and a
    Permission row that flips from Automatically approve to Manually approve (perm) at permAt."""
    c.text(scene, "url", "", LIMITS["inblink.url"], required=False)
    _line_items(c, scene, "steps", LIMITS["inblink.steps"], LIMITS["inblink.step"])
    c.text(scene, "app", "", LIMITS["inblink.app"])
    c.text(scene, "perm", "", LIMITS["inblink.perm"], required=False)


def check_inbask(scene, c):
    """The prompt and the list: a composer whose prompt lines (lines) type in turn and send; at listAt a reply card
    (tag) whose rows (rows: {"who", "what", "level", "at"}) land with an urgency pill and a source-link chip; at linkAt
    the finger taps the first row's link and a mini email peeks out (link, the peek's label)."""
    _line_items(c, scene, "lines", LIMITS["inbask.lines"], LIMITS["inbask.line"])
    c.text(scene, "tag", "", LIMITS["inbask.tag"], required=False)
    _inb_rows(c, scene, "inbask", [("who", True), ("what", True), ("level", True)])
    c.text(scene, "link", "", LIMITS["inbask.link"], required=False)


def check_inbsend(scene, c):
    """The replies and the approval: a chat bubble (ask, ask2) types; a draft email card (to, draft lines) unfolds at
    draftAt; at sendAt a second bubble (send) types; an approval sheet (tool) slides up at toolAt and the finger taps
    Allow once at allowAt; the card flies off as an envelope and the sent chip (sent) pops."""
    c.text(scene, "ask", "", LIMITS["inbsend.ask"])
    c.text(scene, "ask2", "", LIMITS["inbsend.ask2"], required=False)
    c.text(scene, "to", "", LIMITS["inbsend.to"], required=False)
    _line_items(c, scene, "draft", LIMITS["inbsend.draft"], LIMITS["inbsend.line"])
    c.text(scene, "send", "", LIMITS["inbsend.send"])
    c.text(scene, "tool", "", LIMITS["inbsend.tool"], required=False)
    c.text(scene, "sent", "", LIMITS["inbsend.sent"], required=False)


def check_inbtips(scene, c):
    """Approve it yourself, read first, delete the chat: the head; exactly three postcards (tips: {"icon", "big",
    "sub", "at"}) that slide in from the right, each with a postage stamp that thumps on; an optional amber warning
    strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["inbtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["inbtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "✋", "big": "Hindi Auto", "sub": "..."}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["inbtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["inbtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["inbtips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["inbtips.warn"], required=False)


# ---------- AI Dad Hack #43 (ep143, Lola's stories for Kyra: voice mode in Tagalog interviews Lola, then a Claude Doc with a tab per story): lskq, lskset, lsktalk, lskdoc, lsktips ----------
def check_lskq(scene, c):
    """The question hook with the result on screen: the head question; a doc card (title, tag, a "who" badge) whose tabs
    (tabs, 2 to 3) pop in turn and whose quoted lines (lines, 1 to 3) type under the first tab; an optional stamp
    (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["lskq.head"])
    c.text(scene, "title", "", LIMITS["lskq.title"])
    c.text(scene, "tag", "", LIMITS["lskq.tag"], required=False)
    c.text(scene, "who", "", LIMITS["lskq.who"], required=False)
    _line_items(c, scene, "tabs", LIMITS["lskq.tabs"], LIMITS["lskq.tab"])
    _line_items(c, scene, "lines", LIMITS["lskq.lines"], LIMITS["lskq.line"])
    c.text(scene, "stamp", "", LIMITS["lskq.stamp"], required=False)


def _lsk_tile(c, scene, key):
    t = scene.get(key)
    if not isinstance(t, dict):
        return c.error(key, 'must be an object like {"big": "Mic", "sub": "dictation lang", "at": "c1"}')
    c.text(t, "big", f"{key}.", LIMITS["lskset.big"])
    c.text(t, "sub", f"{key}.", LIMITS["lskset.sub"], required=False)


def check_lskset(scene, c):
    """The setup: a settings card (path) whose Voice mode Language row flips from "from" (default English) to lang
    (default Tagalog) with a badge (default Beta) at pickAt, a finger tapping it; then two icon tiles, the mic (mic:
    {"big", "sub", "at"}) that gets crossed out and the sound wave (wave: same) that gets a teal ring."""
    c.text(scene, "path", "", LIMITS["lskset.path"])
    for k in ("from", "lang", "badge"):
        c.text(scene, k, "", LIMITS[f"lskset.{k}"], required=False)
    _lsk_tile(c, scene, "mic")
    _lsk_tile(c, scene, "wave")


def check_lsktalk(scene, c):
    """The typed prompt, then the voice interview: a composer whose prompt lines (lines, 1 to 4) type and send; the
    voice card takes its place at voiceAt with a pulsing sound-wave orb; transcript bubbles (turns: {"who": "claude" or
    "lola", "text", "at"}) pop in turn; the Stop button is tapped at stopAt and a saved chip (saved) pops."""
    _line_items(c, scene, "lines", LIMITS["lsktalk.lines"], LIMITS["lsktalk.line"])
    for i, tn in enumerate(c.entries(scene, "turns", "", LIMITS["lsktalk.turns"])):
        if not isinstance(tn, dict):
            c.error(f"turns[{i}]", 'must be an object like {"who": "lola", "text": "Sa Batangas ako lumaki.", "at": "c1+2"}')
            continue
        if tn.get("who") not in ("claude", "lola"):
            c.error(f"turns[{i}].who", 'must be "claude" or "lola"')
        c.text(tn, "text", f"turns[{i}].", LIMITS["lsktalk.turn"])
    c.text(scene, "saved", "", LIMITS["lsktalk.saved"], required=False)
    c.text(scene, "tag", "", LIMITS["lsktalk.tag"], required=False)


def check_lskdoc(scene, c):
    """Text in the same chat, then the doc: a bubble (ask, ask2) types; Claude's question bubble (question) pops at qAt;
    the doc card (title) rises at docAt, its tabs (tabs, 2 to 4) pop in turn and lines (lines, 0 to 2) type under the
    first; an optional chip (chip, chipAt)."""
    c.text(scene, "ask", "", LIMITS["lskdoc.ask"])
    c.text(scene, "ask2", "", LIMITS["lskdoc.ask2"], required=False)
    c.text(scene, "question", "", LIMITS["lskdoc.question"], required=False)
    c.text(scene, "title", "", LIMITS["lskdoc.title"])
    _line_items(c, scene, "tabs", LIMITS["lskdoc.tabs"], LIMITS["lskdoc.tab"])
    if "lines" in scene:
        _line_items(c, scene, "lines", LIMITS["lskdoc.lines"], LIMITS["lskdoc.line"])
    c.text(scene, "chip", "", LIMITS["lskdoc.chip"], required=False)


def check_lsktips(scene, c):
    """Three tips as polaroids pinned on a string that swing down (tips: {"icon", "big", "sub", "at"}); the head; an
    optional amber warning strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["lsktips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["lsktips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "📱", "big": "Ilapit", "sub": "ang phone kay Lola"}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["lsktips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["lsktips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["lsktips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["lsktips.warn"], required=False)


# ---------- AI Dad Hack #42 (ep142, back-to-work Monday: Kyra duty split around both parents' meetings with the Google Calendar connector, plan first, then events with misis as guest): gcdq, gcdlink, gcdask, gcdadd, gcdtips ----------
GCD_FIRST, GCD_LAST = 8, 17  # the day grid runs 8 AM to 5 PM


def _gcd_people(c, scene, kind):
    if "people" in scene:
        for i, p in enumerate(c.entries(scene, "people", "", LIMITS[f"{kind}.people"])):
            if not is_text(p) or len(p) > LIMITS[f"{kind}.person"]:
                c.error(f"people[{i}]", f"must be text up to {LIMITS[kind + '.person']} characters")


def _gcd_span(c, node, path):
    """from/to: hours on the 8-to-17 grid, in half hours, from before to."""
    a, b = node.get("from"), node.get("to")
    ok = all(is_number(v) and GCD_FIRST <= v <= GCD_LAST and (v * 2) == int(v * 2) for v in (a, b))
    if not ok or a >= b:
        c.error(f"{path}from", f"from/to must be hours {GCD_FIRST} to {GCD_LAST} in half hours, from before to (13.5 = 1:30 PM)")


def _gcd_who(c, node, path):
    w = node.get("who")
    if not isinstance(w, int) or isinstance(w, bool) or w not in (0, 1):
        c.error(f"{path}who", "must be 0 or 1 (which parent in people)")


def _gcd_blocks(c, scene, key, kind):
    blocks = c.entries(scene, key, "", LIMITS[f"{kind}.{key}"])
    spans = []
    for i, b in enumerate(blocks):
        if not isinstance(b, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"who": 0, "from": 8, "to": 10}')
            continue
        _gcd_who(c, b, f"{key}[{i}].")
        _gcd_span(c, b, f"{key}[{i}].")
        if is_number(b.get("from")) and is_number(b.get("to")):
            spans.append((b["from"], b["to"], i))
    spans.sort()
    for (a1, b1, i1), (a2, b2, i2) in zip(spans, spans[1:]):
        if a2 < b1:
            c.error(f"{key}[{i2}]", f"overlaps {key}[{i1}] (one lane, so blocks can't overlap)")
    return blocks


def check_gcdq(scene, c):
    """The question hook with the result on screen: the head question; a Google-Calendar-style day (day, tag) on an
    8 AM to 5 PM grid; meetings (meets: {"text", "from", "to"}) sit grey in the right lane; duty blocks (blocks: {"who": 0
    or 1, "from", "to", "at"}) drop into the left lane in the two parents' colors (people, default Papa / Mama); an
    optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["gcdq.head"])
    c.text(scene, "day", "", LIMITS["gcdq.day"], required=False)
    c.text(scene, "tag", "", LIMITS["gcdq.tag"], required=False)
    _gcd_people(c, scene, "gcdq")
    if "meets" in scene:
        for i, m in enumerate(c.entries(scene, "meets", "", LIMITS["gcdq.meets"])):
            if not isinstance(m, dict):
                c.error(f"meets[{i}]", 'must be an object like {"text": "Client call", "from": 13, "to": 14}')
                continue
            c.text(m, "text", f"meets[{i}].", LIMITS["gcdq.meet"])
            _gcd_span(c, m, f"meets[{i}].")
    _gcd_blocks(c, scene, "blocks", "gcdq")
    c.text(scene, "stamp", "", LIMITS["gcdq.stamp"], required=False)


def check_gcdlink(scene, c):
    """The one-time connect: a browser card (url) whose three numbered steps (steps) tick in turn; a Claude app panel
    whose connector row (app) flips its switch on at toggleAt; optional chips (chips, 0 to 3)."""
    c.text(scene, "url", "", LIMITS["gcdlink.url"], required=False)
    _line_items(c, scene, "steps", LIMITS["gcdlink.steps"], LIMITS["gcdlink.step"])
    c.text(scene, "app", "", LIMITS["gcdlink.app"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["gcdlink.chips"], LIMITS["gcdlink.chip"])


def check_gcdask(scene, c):
    """The prompt and the plan: a Claude composer whose prompt lines (lines, 1 to 5) type in turn, a send tap at sendAt;
    then a reply card (planHead) whose plan rows (plan: {"time", "who": 0 or 1, "note", "at"}) land in turn, each
    tagged with that parent (people, default Papa / Mama)."""
    _line_items(c, scene, "lines", LIMITS["gcdask.lines"], LIMITS["gcdask.line"])
    c.text(scene, "planHead", "", LIMITS["gcdask.planHead"], required=False)
    _gcd_people(c, scene, "gcdask")
    for i, r in enumerate(c.entries(scene, "plan", "", LIMITS["gcdask.plan"])):
        if not isinstance(r, dict):
            c.error(f"plan[{i}]", 'must be an object like {"time": "8–10 AM", "who": 1, "note": "habang may call ka"}')
            continue
        c.text(r, "time", f"plan[{i}].", LIMITS["gcdask.time"])
        _gcd_who(c, r, f"plan[{i}].")
        c.text(r, "note", f"plan[{i}].", LIMITS["gcdask.note"], required=False)


def check_gcdadd(scene, c):
    """The OK and the events: a chat bubble (ask, ask2 a second line) types; an approval card (tool) pops and Allow once
    is tapped at allowAt; then the day grid (day) fills with events (events: {"who", "from", "to"}) dropping in 0.35 s
    apart from addAt, each with a guest badge (guest); an optional note chip (note, noteAt)."""
    c.text(scene, "ask", "", LIMITS["gcdadd.ask"])
    c.text(scene, "ask2", "", LIMITS["gcdadd.ask2"], required=False)
    c.text(scene, "tool", "", LIMITS["gcdadd.tool"], required=False)
    c.text(scene, "day", "", LIMITS["gcdadd.day"], required=False)
    c.text(scene, "guest", "", LIMITS["gcdadd.guest"], required=False)
    _gcd_people(c, scene, "gcdadd")
    _gcd_blocks(c, scene, "events", "gcdadd")
    c.text(scene, "note", "", LIMITS["gcdadd.note"], required=False)


def check_gcdtips(scene, c):
    """Approve it yourself, shared calendars, check it: the head; exactly three tear-off calendar-page cards (tips:
    {"icon", "big", "sub", "at"}) that flip down; an optional amber warning strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["gcdtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["gcdtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "✋", "big": "Needs approval", "sub": "ikaw ang mag-a-approve"}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["gcdtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["gcdtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["gcdtips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["gcdtips.warn"], required=False)


# ---------- AI Dad Hack #41 (ep141, post-Christmas house reset on a Claude whiteboard: dictate a brain dump, groups and arrows, a timeline, find the gap): wbdq, wbdask, wbdsort, wbdtime, wbdtips ----------
def _wbd_items(c, node, key, path, limits, limit):
    for i, item in enumerate(c.entries(node, key, path, limits)):
        if not is_text(item) or len(item) > limit:
            c.error(f"{path}{key}[{i}]", f"must be text up to {limit} characters")


def check_wbdq(scene, c):
    """The question hook with the result on screen: the head question; a whiteboard (title, tag) whose three sections
    (groups: {"name", "items": 1 to 2 sticky notes, "at"}) land in turn, arrows drawing between them at linksAt; an
    optional stamp (stamp, stampAt)."""
    c.text(scene, "head", "", LIMITS["wbdq.head"])
    c.text(scene, "title", "", LIMITS["wbdq.title"], required=False)
    c.text(scene, "tag", "", LIMITS["wbdq.tag"], required=False)
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["wbdq.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"name": "Linis", "items": ["Decor down"]}')
            continue
        c.text(g, "name", f"groups[{i}].", LIMITS["wbdq.name"])
        _wbd_items(c, g, "items", f"groups[{i}].", LIMITS["wbdq.items"], LIMITS["wbdq.item"])
    c.text(scene, "stamp", "", LIMITS["wbdq.stamp"], required=False)


def check_wbdask(scene, c):
    """The dictated brain dump: a Claude composer with a mic that pulses while the dump lines (lines, 1 to 5) appear; a
    check mark taps at doneAt and send at sendAt; a whiteboard artifact card (card) slides in at cardAt; plan chips
    (chips, 1 to 4) pop in turn."""
    _line_items(c, scene, "lines", LIMITS["wbdask.lines"], LIMITS["wbdask.line"])
    c.text(scene, "card", "", LIMITS["wbdask.card"])
    if "chips" in scene:
        _line_items(c, scene, "chips", LIMITS["wbdask.chips"], LIMITS["wbdask.chip"])


def check_wbdsort(scene, c):
    """Claude organizes the dump: sticky notes (notes: {"text", "group": 0 to 2, "at"}) pop scattered on the board, then
    fly into three labeled sections (groups) at sortAt; dependency arrows (links: [from, to] note indexes) draw at linkAt;
    an optional rule tag (rule, ruleAt)."""
    c.text(scene, "title", "", LIMITS["wbdsort.title"], required=False)
    groups = c.entries(scene, "groups", "", LIMITS["wbdsort.groups"])
    for i, g in enumerate(groups):
        if not is_text(g) or len(g) > LIMITS["wbdsort.group"]:
            c.error(f"groups[{i}]", f"must be text up to {LIMITS['wbdsort.group']} characters")
    notes = c.entries(scene, "notes", "", LIMITS["wbdsort.notes"])
    per = [0, 0, 0]
    for i, n in enumerate(notes):
        if not isinstance(n, dict):
            c.error(f"notes[{i}]", 'must be an object like {"text": "Clean the fridge", "group": 0}')
            continue
        c.text(n, "text", f"notes[{i}].", LIMITS["wbdsort.note"])
        g = n.get("group")
        if not isinstance(g, int) or isinstance(g, bool) or not 0 <= g <= 2:
            c.error(f"notes[{i}].group", "must be 0, 1 or 2 (which section)")
        else:
            per[g] += 1
    if any(k > 3 for k in per):
        c.error("notes", "at most 3 notes per section (they stack in one column)")
    links = scene.get("links", [])
    if "links" in scene:
        c.entries(scene, "links", "", LIMITS["wbdsort.links"])
    for i, l in enumerate(links if isinstance(links, list) else []):
        if not (isinstance(l, list) and len(l) == 2 and all(isinstance(k, int) and not isinstance(k, bool) and 0 <= k < len(notes) for k in l) and l[0] != l[1]):
            c.error(f"links[{i}]", "must be [from, to]: two different note indexes")
    c.text(scene, "rule", "", LIMITS["wbdsort.rule"], required=False)


def check_wbdtime(scene, c):
    """The timeline and the gap: a chat bubble whose ask (ask) types; three day columns (days: {"day", "items": 1 to 2})
    rise in turn; a second bubble (gapAsk) types at gapAt; a dashed new sticky (gap: {"text", "day": 0 to 2}) lands in its
    day with a sparkle; an optional note chip (note, noteAt)."""
    c.text(scene, "ask", "", LIMITS["wbdtime.ask"])
    for i, d in enumerate(c.entries(scene, "days", "", LIMITS["wbdtime.days"])):
        if not isinstance(d, dict):
            c.error(f"days[{i}]", 'must be an object like {"day": "Dec 29", "items": ["Decor down"]}')
            continue
        c.text(d, "day", f"days[{i}].", LIMITS["wbdtime.day"])
        _wbd_items(c, d, "items", f"days[{i}].", LIMITS["wbdtime.items"], LIMITS["wbdtime.item"])
    c.text(scene, "gapAsk", "", LIMITS["wbdtime.gapAsk"], required=False)
    gap = scene.get("gap")
    if gap is not None:
        if not isinstance(gap, dict):
            c.error("gap", 'must be an object like {"text": "Check the gas tank", "day": 1}')
        else:
            c.text(gap, "text", "gap.", LIMITS["wbdtime.gap"])
            d = gap.get("day")
            if not isinstance(d, int) or isinstance(d, bool) or not 0 <= d <= 2:
                c.error("gap.day", "must be 0, 1 or 2")
    c.text(scene, "note", "", LIMITS["wbdtime.note"], required=False)


def check_wbdtips(scene, c):
    """Where the board lives and what Free can do: the head; exactly three pinned sticky-note cards (tips: {"icon",
    "big", "sub", "at"}) that swing in; an optional amber warning strip (warn, warnAt)."""
    c.text(scene, "head", "", LIMITS["wbdtips.head"])
    for i, item in enumerate(c.entries(scene, "tips", "", LIMITS["wbdtips.tips"])):
        if not isinstance(item, dict):
            c.error(f"tips[{i}]", 'must be an object like {"icon": "📂", "big": "Artifacts", "sub": "nandoon ang board"}')
            continue
        c.text(item, "icon", f"tips[{i}].", LIMITS["wbdtips.icon"])
        c.text(item, "big", f"tips[{i}].", LIMITS["wbdtips.big"])
        c.text(item, "sub", f"tips[{i}].", LIMITS["wbdtips.sub"], required=False)
    c.text(scene, "warn", "", LIMITS["wbdtips.warn"], required=False)


# ---------- Tiny Toes #05 (ep05, family sync): triblame, tapgrid, triphone ----------
FAMILY_LOOKS = ("man", "woman", "lola", "lolo")


def _family(c, scene, key, limit):
    """Exactly three {"name", "look"} people (look: man, woman, lola or lolo)."""
    who = scene.get(key)
    if not isinstance(who, list) or len(who) != 3:
        c.error(key, 'must be exactly three people like {"name": "Papa", "look": "man"}')
        return
    for i, w in enumerate(who):
        if not isinstance(w, dict):
            c.error(f"{key}[{i}]", 'must be an object like {"name": "Lola", "look": "lola"}')
            continue
        c.text(w, "name", f"{key}[{i}].", limit)
        if w.get("look") not in FAMILY_LOOKS:
            c.error(f"{key}[{i}].look", f"must be one of {list(FAMILY_LOOKS)}")


def check_triblame(scene, c):
    """A three-way blame hook: the question rises, three family tiles (dad, mom, grandma) land, each one's line pops as a
    speech bubble under them (says[i] belongs to who[i]) while a pointing hand flies to the next tile, then a stamp."""
    c.text(scene, "ask", "", LIMITS["triblame.ask"])
    _family(c, scene, "who", LIMITS["triblame.name"])
    says = scene.get("says")
    if not isinstance(says, list) or len(says) != 3:
        c.error("says", "must be exactly three lines, one per person in who")
    else:
        _line_items(c, scene, "says", (3, 3), LIMITS["triblame.say"])
    c.text(scene, "stamp", "", LIMITS["triblame.stamp"], required=False)


def check_tapgrid(scene, c):
    """One-tap logging: a phone with a 2x2 grid of big buttons; at each button's beat a finger taps it, it squishes and
    fills, a ripple rings out and its log row drops into the list under the grid; an optional stamp."""
    c.text(scene, "title", "", LIMITS["tapgrid.title"])
    for i, b in enumerate(c.entries(scene, "btns", "", LIMITS["tapgrid.btns"])):
        if not isinstance(b, dict):
            c.error(f"btns[{i}]", 'must be an object like {"icon": "💧", "label": "Pee", "at": "c1"}')
            continue
        c.text(b, "icon", f"btns[{i}].", LIMITS["tapgrid.icon"])
        c.text(b, "label", f"btns[{i}].", LIMITS["tapgrid.label"])
        c.text(b, "log", f"btns[{i}].", LIMITS["tapgrid.log"], required=False)
    c.text(scene, "who", "", LIMITS["triphone.name"], required=False)
    c.text(scene, "stamp", "", LIMITS["tapgrid.stamp"], required=False)


def check_triphone(scene, c):
    """Live sync: a database hub on top, wired to three family phones; at each event's beat the sender's phone logs the
    row, a data packet zips up its wire to the hub, the hub pulses, two packets fan out to the other phones and the row
    lands on both with the sender's name and time; an optional stamp."""
    c.text(scene, "hub", "", LIMITS["triphone.hub"], required=False)
    _family(c, scene, "phones", LIMITS["triphone.name"])
    for i, e in enumerate(c.entries(scene, "events", "", LIMITS["triphone.events"])):
        if not isinstance(e, dict):
            c.error(f"events[{i}]", 'must be an object like {"from": 2, "icon": "💩", "text": "Poop", "time": "2:14 PM"}')
            continue
        if e.get("from") not in (0, 1, 2):
            c.error(f"events[{i}].from", "must be 0, 1 or 2 (which phone sends it)")
        c.text(e, "icon", f"events[{i}].", LIMITS["triphone.icon"])
        c.text(e, "text", f"events[{i}].", LIMITS["triphone.text"])
        c.text(e, "time", f"events[{i}].", LIMITS["triphone.time"])
    c.text(scene, "stamp", "", LIMITS["triphone.stamp"], required=False)


# ---------- Dad Lesson #12 (ep212, water before six months): zerodrop, lolacup, milkfill, eggtummy, scoopcheck, sunswitch, cupday, wetalarm, jugrefs, bottlecard ----------
WATER_NO_ICONS = ("water", "juice", "tea")
WATER_FLAG_ICONS = ("diaper", "tears", "head")


def check_zerodrop(scene, c):
    """Bold-number hook: a tag, the ask, a water glass that drains to empty while a big number lands beside it at bigAt
    with its label; a note chip."""
    for k in ("tag", "label", "note"):
        c.text(scene, k, "", LIMITS["zerodrop." + k], required=False)
    c.text(scene, "ask", "", LIMITS["zerodrop.ask"])
    c.text(scene, "big", "", LIMITS["zerodrop.big"])


def check_lolacup(scene, c):
    """The dad moment: a hot window with a sun and heat lines, a Lola (woman, grey bun) holds out a little cup toward the
    baby (bow, name tag) in a dad's (man) arms; a Lola chip at chipAt, then the dad's raised hand and a stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["lolacup.name"])
    for k in ("chip", "stop"):
        c.text(scene, k, "", LIMITS["lolacup." + k], required=False)


def check_milkfill(scene, c):
    """Milk already has water: a big milk drop fills with blue up to a line while the percent pops in (pct, pctLabel);
    drink cards (a glass of water, a juice box, a tea cup) pop in and get a coral X one by one; a source line."""
    c.text(scene, "title", "", LIMITS["milkfill.title"], required=False)
    c.text(scene, "pct", "", LIMITS["milkfill.pct"])
    c.text(scene, "pctLabel", "", LIMITS["milkfill.pctLabel"], required=False)
    _tq_rows(scene, c, "nos", "milkfill", WATER_NO_ICONS)
    c.text(scene, "src", "", LIMITS["milkfill.src"], required=False)


def check_eggtummy(scene, c):
    """The why: an egg beside a tiny tummy outline at eggAt (egg label); water pours in and fills it, milk drops bounce
    off at fillAt (fill label); a coral warning chip at warnAt; a source line."""
    for k in ("title", "fill", "warn", "src"):
        c.text(scene, k, "", LIMITS["eggtummy." + k], required=False)
    c.text(scene, "egg", "", LIMITS["eggtummy.egg"])


def check_scoopcheck(scene, c):
    """Formula: a formula tin, a level scoop dipping into a bottle with a fill line; an extra water jug tips toward it and
    gets a coral X; rule rows (ok true = green tick, ok false = coral no) drop in; a source line."""
    c.text(scene, "title", "", LIMITS["scoopcheck.title"], required=False)
    for i, it in enumerate(c.entries(scene, "rules", "", LIMITS["scoopcheck.rules"])):
        if not isinstance(it, dict):
            c.error(f"rules[{i}]", 'must be an object like {"text": "...", "ok": true, "at": "c1"}')
            continue
        c.text(it, "text", f"rules[{i}].", LIMITS["scoopcheck.text"])
        if not isinstance(it.get("ok"), bool):
            c.error(f"rules[{i}].ok", "must be true (do) or false (don't)")
    c.text(scene, "src", "", LIMITS["scoopcheck.src"], required=False)


def check_sunswitch(scene, c):
    """Hot days: a big sun spins its rays over heat lines; two cards flip in under it (a milk drop with hearts for the
    first, a bottle with a speech bubble to a stethoscope for the second), each with a label, a line and a source."""
    c.text(scene, "title", "", LIMITS["sunswitch.title"], required=False)
    for i, it in enumerate(c.entries(scene, "cards", "", LIMITS["sunswitch.cards"])):
        if not isinstance(it, dict):
            c.error(f"cards[{i}]", 'must be an object like {"label": "BREASTFED", "text": "...", "src": "NHS", "at": "c1"}')
            continue
        c.text(it, "label", f"cards[{i}].", LIMITS["sunswitch.label"])
        c.text(it, "text", f"cards[{i}].", LIMITS["sunswitch.text"])
        c.text(it, "src", f"cards[{i}].", LIMITS["sunswitch.src"], required=False)


def check_cupday(scene, c):
    """When water can start: a calendar page flips up to the month badge, a bowl and a little open cup that tips for a
    sip; step chips tick in; a source line."""
    c.text(scene, "title", "", LIMITS["cupday.title"], required=False)
    c.text(scene, "month", "", LIMITS["cupday.month"])
    _tq_rows(scene, c, "steps", "cupday")
    c.text(scene, "src", "", LIMITS["cupday.src"], required=False)


def check_wetalarm(scene, c):
    """Red flags: a coral "PEDIA AGAD" bar with a blinking water drop; rows slide in, each with a moving icon (a dry
    diaper, a crying eye with one small tear, a baby head with a dipping soft spot); a source; a red "emergency agad" card."""
    for k in ("title", "label", "src", "er", "erLabel", "erSrc"):
        c.text(scene, k, "", LIMITS["wetalarm." + k], required=False)
    _tq_rows(scene, c, "rows", "wetalarm", WATER_FLAG_ICONS)


def check_jugrefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a water jug whose level
    rises as each numbered source slides into the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["jugrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["jugrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "WHO", "sub": "who.int", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["jugrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["jugrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["jugrefs.chip"], required=False)


def check_bottlecard(scene, c):
    """The closing teal card; under it the baby (bow) holds a milk bottle, her feet kick, hearts rise."""
    c.text(scene, "tag", "", LIMITS["bottlecard.tag"])
    _items(scene, c, "lines", LIMITS["bottlecard.lines"], LIMITS["bottlecard.line"], "*amber* markup")


# ---------- Dad Lesson #13 (ep213, crossed eyes / duling): eyeq, crossnap, eyelearn, foldpeek, whycheck, eyealarm, eyerefs, peekcard ----------
EYE_FLAG_ICONS = ("cal", "eyes", "toy")


def check_eyeq(scene, c):
    """Question hook: a tag, the ask, a big pair of googly eyes that drift in and out of a cross while a "?" bobs; a
    label and a note chip at noteAt."""
    for k in ("tag", "label", "note"):
        c.text(scene, k, "", LIMITS["eyeq." + k], required=False)
    c.text(scene, "ask", "", LIMITS["eyeq.ask"])


def check_crossnap(scene, c):
    """The dad moment: a living room by a lamp, a dad (man) holds the baby (bow, name tag) whose eyes cross for a moment;
    a mom (woman, long hair) leans in with a "?" bubble; a mom chip at chipAt, then a magnifier and a dad chip at stopAt."""
    c.text(scene, "name", "", LIMITS["crossnap.name"])
    for k in ("chip", "stop"):
        c.text(scene, k, "", LIMITS["crossnap." + k], required=False)


def check_eyelearn(scene, c):
    """Normal at first: two doodle eyes on strings wobble out of line, then a month ruler (0 to 3) fills and they line up
    on a little star; step chips tick in; a source line."""
    c.text(scene, "title", "", LIMITS["eyelearn.title"], required=False)
    _tq_rows(scene, c, "steps", "eyelearn")
    c.text(scene, "src", "", LIMITS["eyelearn.src"], required=False)


def check_foldpeek(scene, c):
    """Only looks crossed: a baby face with a wide nose bridge and inner-corner folds, a "look" tag; a magnifier slides
    over and shows the eyes straight with a green tick at realAt (real tag); a why chip at whyAt; a source line."""
    for k in ("title", "why", "src"):
        c.text(scene, k, "", LIMITS["foldpeek." + k], required=False)
    c.text(scene, "look", "", LIMITS["foldpeek.look"])
    c.text(scene, "real", "", LIMITS["foldpeek.real"])


def check_whycheck(scene, c):
    """Why not wait: two eyes send signal lines to a doodle brain, one eye turns and its line fades to dashes (lazy eye);
    an hourglass with a coral X; numbered rows flip in; a source line."""
    c.text(scene, "title", "", LIMITS["whycheck.title"], required=False)
    _tq_rows(scene, c, "rows", "whycheck")
    c.text(scene, "src", "", LIMITS["whycheck.src"], required=False)


def check_eyealarm(scene, c):
    """Red flags: a teal "kausapin si pedia" bar with a blinking eye; rows slide in, each with a moving icon (a calendar
    page with a 3, two eyes that cross, a rattle that swings while the eyes stay put); a source; a red "pedia agad" card."""
    for k in ("title", "label", "src", "er", "erLabel", "erSrc"):
        c.text(scene, k, "", LIMITS["eyealarm." + k], required=False)
    _tq_rows(scene, c, "rows", "eyealarm", EYE_FLAG_ICONS)


def check_eyerefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; an eye chart whose rows light
    up as each numbered source slides into the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["eyerefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["eyerefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["eyerefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["eyerefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["eyerefs.chip"], required=False)


def check_peekcard(scene, c):
    """The closing teal card; under it the baby (bow) peeks over a blanket with bright straight eyes that follow a little
    star, and blinks."""
    c.text(scene, "tag", "", LIMITS["peekcard.tag"])
    _items(scene, c, "lines", LIMITS["peekcard.lines"], LIMITS["peekcard.line"], "*amber* markup")


# ---------- Dad Lesson #14 (ep214, bunbunan / soft spot): spotq, chestnap, skullmap, pulsefeel, spotclose, domealarm, bonnetrefs, palmcard ----------
SPOT_FLAG_ICONS = ("dip", "diaper", "lips")


def check_spotq(scene, c):
    """Question hook: a tag, the ask, a baby's head from the top with a diamond soft spot that beats while a hand reaches in,
    hesitates and pulls back; a "?" bobs; a label and a note chip at noteAt."""
    for k in ("tag", "label", "note"):
        c.text(scene, k, "", LIMITS["spotq." + k], required=False)
    c.text(scene, "ask", "", LIMITS["spotq.ask"])


def check_chestnap(scene, c):
    """The dad moment: a couch at night, a dad (man) leans back with the baby (bow, name tag) asleep on his chest, her soft
    spot beating, z's floating; a mom (woman, long hair) leans in with a "!" bubble and a chip at chipAt; a magnifier and a
    dad chip at stopAt."""
    c.text(scene, "name", "", LIMITS["chestnap.name"])
    for k in ("chip", "stop"):
        c.text(scene, k, "", LIMITS["chestnap." + k], required=False)


def check_skullmap(scene, c):
    """A top-down head map: the front diamond and the back triangle get labels with the first row, growth arrows push out
    with the second, a shield lands with the third; rows with diamond numbers; a source line."""
    c.text(scene, "title", "", LIMITS["skullmap.title"], required=False)
    _tq_rows(scene, c, "rows", "skullmap")
    c.text(scene, "src", "", LIMITS["skullmap.src"], required=False)


def check_pulsefeel(scene, c):
    """A side-profile head whose soft spot beats with a heart and a heartbeat line; at bulgeAt she lies back crying and the
    spot bumps up, at backAt she is upright and calm and it settles; rows tick in; a source line."""
    c.text(scene, "title", "", LIMITS["pulsefeel.title"], required=False)
    _tq_rows(scene, c, "rows", "pulsefeel")
    c.text(scene, "src", "", LIMITS["pulsefeel.src"], required=False)


def check_spotclose(scene, c):
    """A month ruler (0 to 24) fills; each card's band is shaded and its soft-spot mark shrinks to a dot when the fill passes
    the band's end; labeled cards land; a source line."""
    c.text(scene, "title", "", LIMITS["spotclose.title"], required=False)
    for i, cd in enumerate(c.entries(scene, "cards", "", LIMITS["spotclose.cards"])):
        if not isinstance(cd, dict):
            c.error(f"cards[{i}]", 'must be an object like {"label": "LIKOD", "text": "...", "band": [1, 3], "at": "c0+1"}')
            continue
        c.text(cd, "label", f"cards[{i}].", LIMITS["spotclose.label"])
        c.text(cd, "text", f"cards[{i}].", LIMITS["spotclose.text"])
        b = cd.get("band")
        if not (isinstance(b, list) and len(b) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in b)
                and 0 <= b[0] < b[1] <= 24):
            c.error(f"cards[{i}].band", "must be [from, to] in months, 0 to 24, from < to")
    c.text(scene, "src", "", LIMITS["spotclose.src"], required=False)


def check_domealarm(scene, c):
    """Red flags: an amber "pedia agad" bar with a beating siren dot; rows slide in, each with a moving icon (a head top
    whose soft spot dips, a diaper with one small drop, dry lips that crack); a source; a red emergency card at erAt."""
    for k in ("title", "label", "src", "er", "erLabel", "erSrc"):
        c.text(scene, k, "", LIMITS["domealarm." + k], required=False)
    _tq_rows(scene, c, "rows", "domealarm", SPOT_FLAG_ICONS)


def check_bonnetrefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a knit bonnet whose stripes
    fill with colour as each numbered source slides into the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["bonnetrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["bonnetrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["bonnetrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["bonnetrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["bonnetrefs.chip"], required=False)


def check_palmcard(scene, c):
    """The closing teal card; under it the baby (bow) sleeps on a pillow while a dad's palm rests on her head and strokes
    slowly."""
    c.text(scene, "tag", "", LIMITS["palmcard.tag"])
    _items(scene, c, "lines", LIMITS["palmcard.lines"], LIMITS["palmcard.line"], "*amber* markup")


# ---------- Dad Lesson #15 (ep215, hinga ni baby / newborn breathing): breathq, cribwatch, pausewave, noisecheck, calmcheck, lungalarm, mobilerefs, breathcard ----------
NOISE_ICONS = ("gurgle", "sniff", "sneeze", "yawn")
LUNG_FLAG_ICONS = ("pause", "blue", "work", "wake")


def check_breathq(scene, c):
    """Question hook: a tag, the ask, a sleeping baby (bow) in profile whose belly rises with a breath line that runs, goes
    flat (a pause) and then wiggles fast; a "?" pops during the flat part; a label and a note chip at noteAt."""
    for k in ("tag", "label", "note"):
        c.text(scene, k, "", LIMITS["breathq." + k], required=False)
    c.text(scene, "ask", "", LIMITS["breathq.ask"])


def check_cribwatch(scene, c):
    """The dad moment: a dark nursery, a crib with the baby (bow, name tag) asleep on her back, a dad (man) leaning over the
    rail with a phone light; a wall clock (clock text); a dad "?!" bubble and a chip at chipAt; a stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["cribwatch.name"])
    for k in ("clock", "chip", "stop"):
        c.text(scene, k, "", LIMITS["cribwatch." + k], required=False)


def check_pausewave(scene, c):
    """Periodic breathing: a breath line draws regular bumps, goes flat under a pause bracket (pause text) while a stopwatch
    sweeps, then a burst of quick bumps; a skin swatch keeps its colour with a tick; rows land; a source line."""
    c.text(scene, "title", "", LIMITS["pausewave.title"], required=False)
    c.text(scene, "pause", "", LIMITS["pausewave.pause"], required=False)
    _tq_rows(scene, c, "rows", "pausewave")
    c.text(scene, "src", "", LIMITS["pausewave.src"], required=False)


def check_noisecheck(scene, c):
    """Normal noises: two to four tiles flip in, each with its own moving doodle (gurgle bubbles, a sniffing nose, a sneeze
    burst, a yawn) and a NORMAL tick; a source line."""
    c.text(scene, "title", "", LIMITS["noisecheck.title"], required=False)
    _tq_rows(scene, c, "tiles", "noisecheck", NOISE_ICONS)
    c.text(scene, "src", "", LIMITS["noisecheck.src"], required=False)


def check_calmcheck(scene, c):
    """How to check calmly: a baby face with a magnifier sweeping over her lips (a colour chip ticks), a little hourglass that
    flips, a phone that rings for the pedia with the last row; numbered rows; a source line."""
    c.text(scene, "title", "", LIMITS["calmcheck.title"], required=False)
    _tq_rows(scene, c, "rows", "calmcheck")
    c.text(scene, "src", "", LIMITS["calmcheck.src"], required=False)


def check_lungalarm(scene, c):
    """Red flags: a red "emergency agad" bar with a flashing siren; rows drop in, each with a moving icon (a stopwatch past
    ten, blue lips, a chest working hard, closed eyes that won't open); a source; an amber "kausapin si pedia" card at noteAt."""
    for k in ("title", "label", "src", "note", "noteLabel", "noteSrc"):
        c.text(scene, k, "", LIMITS["lungalarm." + k], required=False)
    _tq_rows(scene, c, "rows", "lungalarm", LUNG_FLAG_ICONS)


def check_mobilerefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a crib mobile whose hanging
    shapes light up one by one as each numbered source slides into the list with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["mobilerefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["mobilerefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["mobilerefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["mobilerefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["mobilerefs.chip"], required=False)


def check_breathcard(scene, c):
    """The closing teal card; under it the baby (bow) sleeps on her back under a little blanket that rises and falls with
    soft breath puffs."""
    c.text(scene, "tag", "", LIMITS["breathcard.tag"])
    _items(scene, c, "lines", LIMITS["breathcard.lines"], LIMITS["breathcard.line"], "*amber* markup")


# ---------- Dad Lesson #16 (ep216, flat head / unan na may butas): flatq, crownpat, platemap, pillowx, turnweek, tiltflag, quiltrefs, cuddlecard ----------
TURN_ICONS = ("swap", "tummy", "hold", "seat")
TILT_ICONS = ("shape", "tilt", "turn", "same")


def check_flatq(scene, c):
    """Myth hook: a tag, the ask, a donut pillow (a pillow with a hole) that wobbles under a baby's head in profile, a "?"
    that bobs; a label; a note chip slams at noteAt."""
    for k in ("tag", "label", "note"):
        c.text(scene, k, "", LIMITS["flatq." + k], required=False)
    c.text(scene, "ask", "", LIMITS["flatq.ask"])


def check_crownpat(scene, c):
    """The dad moment: a dad (man) rocks the baby (bow, name tag) on his arm and his hand pats the back of her head, where a
    dashed flat line glows; Lola (woman, grey bun) holds up a donut pillow with her chip at chipAt; a stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["crownpat.name"])
    for k in ("chip", "stop"):
        c.text(scene, k, "", LIMITS["crownpat." + k], required=False)


def check_platemap(scene, c):
    """Why it flattens: a baby head seen from above with the skull plates and their seams drawing in (first row), a mattress
    pressing one spot that flattens and glows (second), a brain with a tick (third); numbered rows; a source line."""
    c.text(scene, "title", "", LIMITS["platemap.title"], required=False)
    _tq_rows(scene, c, "rows", "platemap")
    c.text(scene, "src", "", LIMITS["platemap.src"], required=False)


def check_pillowx(scene, c):
    """The pillow myth: a donut pillow drops in, a red X draws across it and a stamp slams at stampAt; an empty crib with a
    baby on her back gets a tick; rows with crossed or ticked markers; a source line."""
    for k in ("title", "stamp", "src"):
        c.text(scene, k, "", LIMITS["pillowx." + k], required=False)
    _tq_rows(scene, c, "rows", "pillowx")


def check_turnweek(scene, c):
    """What works: two to four tiles pop in, each with its own moving doodle (a crib whose baby swaps ends with a turning
    arrow, a baby on her tummy lifting her head, a dad holding her upright, a car seat with a shrinking timer); an amber
    note at noteAt; a source line."""
    for k in ("title", "note", "src"):
        c.text(scene, k, "", LIMITS["turnweek." + k], required=False)
    _tq_rows(scene, c, "tiles", "turnweek", TURN_ICONS)


def check_tiltflag(scene, c):
    """When to talk to the pedia: an amber "kausapin si pedia" bar with a speech bubble that pulses; rows drop in, each with
    a moving icon (a head outline with a "?", a tilted head, a head that can't turn past a stop, a repeat arrow with no
    change); a source line."""
    for k in ("title", "label", "src"):
        c.text(scene, k, "", LIMITS["tiltflag." + k], required=False)
    _tq_rows(scene, c, "rows", "tiltflag", TILT_ICONS)


def check_quiltrefs(scene, c):
    """The sources scene: "Hindi hula." headline; a "MGA PINAGBATAYAN · checked MM/YYYY" tag; a baby quilt whose patches
    fill with colour one by one as each numbered source slides in with a tick; a chip."""
    c.text(scene, "headline", "", LIMITS["quiltrefs.headline"], required=False)
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["quiltrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["quiltrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["quiltrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')
    c.text(scene, "chip", "", LIMITS["quiltrefs.chip"], required=False)


def check_cuddlecard(scene, c):
    """The closing teal card; under it a dad (man) holds the baby (bow) upright on his chest, sways, and hearts float up."""
    c.text(scene, "tag", "", LIMITS["cuddlecard.tag"])
    _items(scene, c, "lines", LIMITS["cuddlecard.lines"], LIMITS["cuddlecard.line"], "*amber* markup")

# ---------- Dad Lesson #17 (ep217, Myth or fact? masasanay sa karga): sabinila, downup, crymeter, bigverdict, cribbreak, crytalk, verdictrefs, lolahug ----------
CRYTALK_ICONS = ("worry", "cry", "weak", "odd")


def _ka_texts(scene, c, kind, keys):
    for k in keys:
        c.text(scene, k, "", LIMITS[f"{kind}.{k}"], required=False)


def check_sabinila(scene, c):
    """The belief hook: a tag, the belief as a question, lola rocking with a raised finger and a speech bubble (a dad holding a baby), two empty myth / fact stamps that wobble at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "sabinila", ("tag",))
    c.text(scene, "ask", "", LIMITS["sabinila.ask"])


def check_downup(scene, c):
    """Why people say it: two panels, the baby put down in a crib cries, the same baby on a dad's (man) chest is calm, a note at noteAt."""
    _ka_texts(scene, c, "downup", ("title", "note"))
    _tq_rows(scene, c, "rows", "downup")


def check_crymeter(scene, c):
    """What the sources say: a crying baby next to an 'iyak' meter that drains partway while the calm face takes over, rows with a source chip, an empty verdict box at blankAt; the meter drains at dropAt."""
    _ka_texts(scene, c, "crymeter", ("title", "blank"))
    _tq_rows(scene, c, "rows", "crymeter", src=True)


def check_bigverdict(scene, c):
    """The verdict: myth and fact take turns lighting up, then a full-size stamp slams with a burst, a label, a source line. The stamp lands at stampAt, the label at labelAt."""
    c.text(scene, "ask", "", LIMITS["bigverdict.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "bigverdict", ("label", "src"))


def check_cribbreak(scene, c):
    """The safe break: the baby on her back in a bare crib while a dad (man) on a stool breathes in and out, ticked rows, a red warning at warnAt."""
    _ka_texts(scene, c, "cribbreak", ("title", "warn", "src"))
    _tq_rows(scene, c, "rows", "cribbreak")


def check_crytalk(scene, c):
    """When to get help: two stacked groups, amber 'kausapin si pedia' then red 'emergency agad', rows with moving faces."""
    _ka_texts(scene, c, "crytalk", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["crytalk.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["crytalk.label"])
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["crytalk.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in CRYTALK_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(CRYTALK_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["crytalk.text"])


def check_verdictrefs(scene, c):
    """The sources: a headline, a checked tag, numbered cards, a magnifier with a tick that hops from card to card, a chip at chipAt."""
    _ka_texts(scene, c, "verdictrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["verdictrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["verdictrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["verdictrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_lolahug(scene, c):
    """The closing teal card; under it lola hugs the baby and sways while hearts float up."""
    c.text(scene, "tag", "", LIMITS["lolahug.tag"])
    _items(scene, c, "lines", LIMITS["lolahug.lines"], LIMITS["lolahug.line"], "*amber* markup")


# ---------- Dad Lesson #18 (ep218, Myth or fact? sipon 'pag tag-ulan): ulanq, rainpane, dropscope, splashstamp, sinksuds, umbreltier, puddlerefs, payongcard ----------
UMBRELTIER_ICONS = ("call", "fever", "diaper", "lungs", "ribs")


def check_ulanq(scene, c):
    """The belief hook: a tag, the belief as a question, a rain cloud dripping beside a sniffly baby (bow) with a tissue box; two empty myth / fact tags that swing at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "ulanq", ("tag",))
    c.text(scene, "ask", "", LIMITS["ulanq.ask"])


def check_rainpane(scene, c):
    """Why people say it: two panels, rain streaking down a window outside, a family indoors (dad a man, mom a woman, the baby) with an 'atchoo' bubble and tissues; a note at noteAt."""
    _ka_texts(scene, c, "rainpane", ("title", "note"))
    _tq_rows(scene, c, "rows", "rainpane")


def check_dropscope(scene, c):
    """What the sources say: a magnifier sweeps over a raindrop and finds spiky virus blobs inside the lens; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "dropscope", ("title", "blank"))
    _tq_rows(scene, c, "rows", "dropscope", src=True)


def check_splashstamp(scene, c):
    """The verdict: two hanging tags (MYTH, FACT) take turns swinging, then a round stamp lands at stampAt with a splash of drops; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["splashstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "splashstamp", ("label", "src"))


def check_sinksuds(scene, c):
    """What to do: two hands wash under a tap while soap bubbles rise; numbered rows; an amber note at warnAt; a source line."""
    _ka_texts(scene, c, "sinksuds", ("title", "warn", "src"))
    _tq_rows(scene, c, "rows", "sinksuds")


def check_umbreltier(scene, c):
    """When to get help: two or three stacked tiers under umbrella tabs (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons."""
    _ka_texts(scene, c, "umbreltier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["umbreltier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["umbreltier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["umbreltier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in UMBRELTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(UMBRELTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["umbreltier.text"])


def check_puddlerefs(scene, c):
    """The sources: a headline, a checked tag, numbered cards that drop in like raindrops and ripple, a chip at chipAt."""
    _ka_texts(scene, c, "puddlerefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["puddlerefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "CDC", "sub": "cdc.gov", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["puddlerefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["puddlerefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_payongcard(scene, c):
    """The closing teal card; under it a dad (man) holds an umbrella over the baby while rain falls around them."""
    c.text(scene, "tag", "", LIMITS["payongcard.tag"])
    _items(scene, c, "lines", LIMITS["payongcard.lines"], LIMITS["payongcard.line"], "*amber* markup")


# ---------- Dad Lesson #19 (ep219, butlig sa mukha: milia vs baby acne): bumpcount, mirrorpeek, twinbumps, bumpclock, dodont, skinladder, soaprefs, kisscard ----------
BUMPLOOKS = ("milia", "acne")
DODONT_ICONS = ("squeeze", "oil", "scrub", "cream")
SKINLADDER_ICONS = ("worse", "blister", "infect", "fever", "weak")


def check_bumpcount(scene, c):
    """Bold-number hook: a tag, the ask, a baby face (bow) where tiny white dots pop onto the nose and cheeks; a big number slams in at bigAt with a label; a note at noteAt."""
    _ka_texts(scene, c, "bumpcount", ("tag", "label", "note"))
    c.text(scene, "ask", "", LIMITS["bumpcount.ask"])
    c.text(scene, "big", "", LIMITS["bumpcount.big"])


def check_mirrorpeek(scene, c):
    """The dad moment: a dad (man) holds the baby girl (bow), mom (a woman) leans in, a zoom circle shows tiny bumps on her cheek; mom's chip at chipAt, the dad's stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["mirrorpeek.name"])
    _ka_texts(scene, c, "mirrorpeek", ("chip", "stop"))


def check_twinbumps(scene, c):
    """Side by side: two cards (milia: white pearls; acne: small red bumps) each with a zoomed skin circle whose bumps pulse; rows tick in at their beats; a source line."""
    _ka_texts(scene, c, "twinbumps", ("title", "src"))
    for i, cd in enumerate(c.entries(scene, "cards", "", LIMITS["twinbumps.cards"])):
        if not isinstance(cd, dict):
            c.error(f"cards[{i}]", 'must be an object like {"name": "Milia", "look": "milia", "at": "c1", "rows": [...]}')
            continue
        c.text(cd, "name", f"cards[{i}].", LIMITS["twinbumps.name"])
        if cd.get("look") not in BUMPLOOKS:
            c.error(f"cards[{i}].look", f"must be one of {', '.join(BUMPLOOKS)}")
        _tq_rows(cd, c, "rows", "twinbumps")


def check_bumpclock(scene, c):
    """When they fade: a month ruler (birth to 6 months) with a bar per item that grows from its start to its end (a fading tail when "fade" is true), labels, a calendar that flips; a note and a source line."""
    _ka_texts(scene, c, "bumpclock", ("title", "note", "src"))
    for i, b in enumerate(c.entries(scene, "bars", "", LIMITS["bumpclock.bars"])):
        if not isinstance(b, dict):
            c.error(f"bars[{i}]", 'must be an object like {"name": "Milia", "from": 0, "to": 2, "label": "...", "at": "c1"}')
            continue
        c.text(b, "name", f"bars[{i}].", LIMITS["bumpclock.name"])
        c.text(b, "label", f"bars[{i}].", LIMITS["bumpclock.label"], required=False)
        f, t = b.get("from"), b.get("to")
        if not (isinstance(f, (int, float)) and isinstance(t, (int, float)) and 0 <= f < t <= 6):
            c.error(f"bars[{i}]", '"from" and "to" must be months with 0 <= from < to <= 6')


def check_dodont(scene, c):
    """Care: a washcloth dabs a baby's face beside a little basin; a green GAWIN card whose rows tick in, a red IWASAN card whose icons get crossed out; a note at noteAt; a source line."""
    _ka_texts(scene, c, "dodont", ("title", "note", "src"))
    _tq_rows(scene, c, "dos", "dodont")
    _tq_rows(scene, c, "donts", "dodont", icons=DODONT_ICONS)


def check_skinladder(scene, c):
    """When to get help: a clipboard with two or three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving skin icons; a source line."""
    _ka_texts(scene, c, "skinladder", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["skinladder.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["skinladder.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["skinladder.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in SKINLADDER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(SKINLADDER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["skinladder.text"])


def check_soaprefs(scene, c):
    """The sources: a headline, a checked tag, cards with a soap-bar number badge that slide in while bubbles rise; a chip at chipAt."""
    _ka_texts(scene, c, "soaprefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["soaprefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["soaprefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["soaprefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_kisscard(scene, c):
    """The closing teal card; under it a dad (man) gives the baby girl (bow) a cheek kiss while hearts float up."""
    c.text(scene, "tag", "", LIMITS["kisscard.tag"])
    _items(scene, c, "lines", LIMITS["kisscard.lines"], LIMITS["kisscard.line"], "*amber* markup")


# ---------- Dad Lesson #20 (ep220, cradle cap / parang balakubak): flakepov, towelhair, capnamed, softbrush, nopickx, hairgrow, capflags, combrefs, brushcard ----------
SOFTBRUSH_ICONS = ("oil", "brush", "shampoo")
NOPICKX_ICONS = ("pick", "bottle", "olive")
CAPFLAGS_ICONS = ("slow", "spread", "ooze", "swell", "hurt")


def check_flakepov(scene, c):
    """POV hook: a POV tag, the ask, a baby's head from above with yellow-white flakes; a finger creeps toward them and a big stop hand pops up at stopAt with a coral chip; an optional note at noteAt."""
    _ka_texts(scene, c, "flakepov", ("tag", "stop", "note"))
    c.text(scene, "ask", "", LIMITS["flakepov.ask"])


def check_towelhair(scene, c):
    """The dad moment: after the bath a dad (man) dries the baby girl's (bow) hair with a towel, mom (a woman) leans in with a "?", a zoom circle shows flakes on her scalp; mom's chip at chipAt, the dad's stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["towelhair.name"])
    _ka_texts(scene, c, "towelhair", ("chip", "stop"))


def check_capnamed(scene, c):
    """Names it: a name banner over a zoomed scalp circle whose greasy scales shimmer, a big stat with a label at statAt, "not" chips that land with a strike at their beats, a note at noteAt, a source line."""
    _ka_texts(scene, c, "capnamed", ("title", "stat", "statLabel", "note", "src"))
    c.text(scene, "name", "", LIMITS["capnamed.name"])
    _tq_rows(scene, c, "nots", "capnamed")


def check_softbrush(scene, c):
    """Care steps: numbered step cards that drop in at their beats, each with a moving icon (an oil drop falls, a soft brush strokes, shampoo bubbles rise); a source line."""
    _ka_texts(scene, c, "softbrush", ("title", "src"))
    _tq_rows(scene, c, "steps", "softbrush", icons=SOFTBRUSH_ICONS)


def check_nopickx(scene, c):
    """What to avoid: a red IWASAN list whose icons get a red X drawn over them at their beats, a note at noteAt, a hair chip at hairAt (a small strand that regrows), a source line."""
    _ka_texts(scene, c, "nopickx", ("title", "note", "hair", "src"))
    _tq_rows(scene, c, "donts", "nopickx", icons=NOPICKX_ICONS)


def check_hairgrow(scene, c):
    """How long: three baby heads on a path, flakes fading and hair growing from one to the next, each with a label at its beat; a note at noteAt; a source line."""
    _ka_texts(scene, c, "hairgrow", ("title", "note", "src"))
    _tq_rows(scene, c, "stages", "hairgrow")


def check_capflags(scene, c):
    """When to get help: a bath-towel board with two or three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line."""
    _ka_texts(scene, c, "capflags", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["capflags.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["capflags.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["capflags.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in CAPFLAGS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(CAPFLAGS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["capflags.text"])


def check_combrefs(scene, c):
    """The sources: a headline, a checked tag, cards with a comb-tooth number tab that swing in while a little comb slides along each card; a chip at chipAt."""
    _ka_texts(scene, c, "combrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["combrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["combrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["combrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_brushcard(scene, c):
    """The closing teal card; under it a dad (man) gently brushes the baby girl's (bow) hair with a soft brush while sparkles twinkle."""
    c.text(scene, "tag", "", LIMITS["brushcard.tag"])
    _items(scene, c, "lines", LIMITS["brushcard.lines"], LIMITS["brushcard.line"], "*amber* markup")


# ---------- Dad Lesson #21 (ep221, Myth or fact? andador para maglakad): andq, walkwhy, walkcheck, walkhazard, walkstamp, walkswap, walktier, wheelrefs, walkcard ----------
WALKHAZARD_ICONS = ("stairs", "hot", "water", "poison")
WALKSWAP_ICONS = ("center", "playpen", "chair")
WALKTIER_ICONS = ("worry", "bump", "sleepy", "zap")


def check_andq(scene, c):
    """The belief hook: a tag, the belief as a question, a baby girl (bow) in a wheeled walker rolling side to side while a lola (a woman) points and cheers; two empty MYTH / FACT tags that bounce in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "andq", ("tag",))
    c.text(scene, "ask", "", LIMITS["andq.ask"])


def check_walkwhy(scene, c):
    """Why people say it: two panels, the baby standing tall in a walker (a ruler pops up beside her) and the baby zooming across the floor with speed lines; a note at noteAt."""
    _ka_texts(scene, c, "walkwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "walkwhy")


def check_walkcheck(scene, c):
    """What the sources say: a walker races across a track past a stopwatch whose hand spins, a 3 ft tape stretches under it; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "walkcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "walkcheck", src=True)


def check_walkhazard(scene, c):
    """The dangers: four tiles (stairs, hot, water, poison) that flip in at their beats, each with a moving icon; an amber warning at warnAt; a source line."""
    _ka_texts(scene, c, "walkhazard", ("title", "warn", "src"))
    _tq_rows(scene, c, "tiles", "walkhazard", icons=WALKHAZARD_ICONS)


def check_walkstamp(scene, c):
    """The verdict: two tags (MYTH, FACT) on a little wheeled cart roll left and right until stampAt, then a round stamp lands and the wheels pop off; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["walkstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "walkstamp", ("label", "src"))


def check_walkswap(scene, c):
    """What to do: the walker drops into a bin (amber note at warnAt), then rows with safer swaps (activity center without wheels, playpen, high chair), each with a small moving icon; a source line."""
    _ka_texts(scene, c, "walkswap", ("title", "warn", "src"))
    _tq_rows(scene, c, "rows", "walkswap", icons=WALKSWAP_ICONS)


def check_walktier(scene, c):
    """When to get help: two or three tiers on floor tiles (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line."""
    _ka_texts(scene, c, "walktier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["walktier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["walktier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["walktier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in WALKTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(WALKTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["walktier.text"])


def check_wheelrefs(scene, c):
    """The sources: a headline, a checked tag, cards with a wheel number badge that roll in from the left and keep turning; a chip at chipAt."""
    _ka_texts(scene, c, "wheelrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["wheelrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["wheelrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["wheelrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_walkcard(scene, c):
    """The closing teal card; under it a dad (man) sits on the floor holding the baby girl (bow) up on her feet while she bounces, hearts float up."""
    c.text(scene, "tag", "", LIMITS["walkcard.tag"])
    _items(scene, c, "lines", LIMITS["walkcard.lines"], LIMITS["walkcard.line"], "*amber* markup")


# ---------- Dad Lesson #22 (ep222, newborn jaundice / paninilaw): tintq, lolawindow, bilidown, lightlook, sunnope, feedclock, tintflags, lamprefs, glowcard ----------
LIGHTLOOK_ICONS = ("light", "eye", "press")
TINTFLAGS_ICONS = ("spread", "diaper", "calendar", "newborn", "sleepy", "floppy")


def check_tintq(scene, c):
    """Question hook: a tag, the ask, a baby's face (bow) whose skin slowly tints yellow from the face down while a little sun-glow pulses; a chip at chipAt."""
    _ka_texts(scene, c, "tintq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["tintq.ask"])


def check_lolawindow(scene, c):
    """The dad moment: a window with a sun, lola (a woman, gray bun) points at it with a speech chip at chipAt, a dad (man) holds the baby girl (bow, a faint yellow face) and hesitates; a name tag; the dad's stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["lolawindow.name"])
    _ka_texts(scene, c, "lolawindow", ("chip", "stop"))


def check_bilidown(scene, c):
    """Names it: a name banner, a baby outline whose yellow tint slides down from the face to the legs as zone labels land at their beats, a day chip at dayAt, a note at noteAt, a source line."""
    _ka_texts(scene, c, "bilidown", ("title", "day", "note", "src"))
    c.text(scene, "name", "", LIMITS["bilidown.name"])
    _tq_rows(scene, c, "zones", "bilidown")


def check_lightlook(scene, c):
    """How to check: numbered cards drop in at their beats, each with a moving icon (a sun and lamp glow, an eye blinks with a tongue peek, a finger presses a nose and the spot pales); a note at noteAt; a source line."""
    _ka_texts(scene, c, "lightlook", ("title", "note", "src"))
    _tq_rows(scene, c, "looks", "lightlook", icons=LIGHTLOOK_ICONS)


def check_sunnope(scene, c):
    """Sunlight? A window with a bright sun and a crib in its light; a red X draws over the window at xAt; a source quote card at quoteAt; a note at noteAt; a source line."""
    _ka_texts(scene, c, "sunnope", ("title", "note", "src"))
    c.text(scene, "quote", "", LIMITS["sunnope.quote"])


def check_feedclock(scene, c):
    """What helps: a clock face whose rim fills with twelve milk drops one by one, a big count with a label, a five-day calendar chip that ticks at chipAt, a source line."""
    _ka_texts(scene, c, "feedclock", ("title", "countLabel", "chip", "src"))
    c.text(scene, "count", "", LIMITS["feedclock.count"])


def check_tintflags(scene, c):
    """When to get help: a sun-yellow board with two or three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line."""
    _ka_texts(scene, c, "tintflags", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["tintflags.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "now", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["tintflags.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["tintflags.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in TINTFLAGS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(TINTFLAGS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["tintflags.text"])


def check_lamprefs(scene, c):
    """The sources: a headline, a checked tag, cards with a round sun-glow number badge that rise in at their beats; a chip at chipAt."""
    _ka_texts(scene, c, "lamprefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["lamprefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["lamprefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["lamprefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_glowcard(scene, c):
    """The closing teal card; under it a dad (man) feeds the baby girl (bow) with a bottle while little hearts float up."""
    c.text(scene, "tag", "", LIMITS["glowcard.tag"])
    _items(scene, c, "lines", LIMITS["glowcard.lines"], LIMITS["glowcard.line"], "*amber* markup")


# ---------- Dad Lesson #23 (ep223, blocked tear duct / luha at muta): tearq, mutamorn, ductmap, cottonsteps, swabmaybe, ductyear, eyetiers, tissuerefs, eyecard ----------
COTTONSTEPS_ICONS = ("hands", "bowl", "wipe")
EYETIERS_ICONS = ("pus", "lid", "lump", "month", "cloudy", "fever", "sick")


def check_tearq(scene, c):
    """Question hook: a tag, the ask, a smiling, wide-awake swaddled baby girl (bow) with a tear rolling down one cheek and a little crust at the eye's inner corner; a chip at chipAt."""
    _ka_texts(scene, c, "tearq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["tearq.ask"])


def check_mutamorn(scene, c):
    """The dad moment: a sunrise window, a dad (man) holding the baby girl (bow) with a teary eye, a "?" over him at chipAt; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["mutamorn.name"])
    _ka_texts(scene, c, "mutamorn", ("chip", "stop"))


def check_ductmap(scene, c):
    """Names it: a name banner, a whole smiling baby with a round close-up of her eye whose tear duct fills, a plug pops at plugAt and tears spill down the cheek; a stat chip at statAt; a note at noteAt; a source line."""
    _ka_texts(scene, c, "ductmap", ("title", "stat", "note", "src"))
    c.text(scene, "name", "", LIMITS["ductmap.name"])


def check_cottonsteps(scene, c):
    """How to clean: numbered steps on a dashed path, each with a moving icon (hands, bowl, wipe); a note at noteAt; a source line."""
    _ka_texts(scene, c, "cottonsteps", ("title", "note", "src"))
    _tq_rows(scene, c, "steps", "cottonsteps", icons=COTTONSTEPS_ICONS)


def check_swabmaybe(scene, c):
    """Massage? An "optional" badge at badgeAt, an eye with a cotton swab pressing gently at the inner corner, rule rows whose check marks draw in at their beats; a source line."""
    _ka_texts(scene, c, "swabmaybe", ("title", "badge", "src"))
    _tq_rows(scene, c, "rules", "swabmaybe")


def check_ductyear(scene, c):
    """How long: a twelve-month track filling one segment at a time, a big number at bigAt with a label, a smiling baby (bow), a chip at chipAt, a teal note at noteAt, a source line."""
    _ka_texts(scene, c, "ductyear", ("title", "bigLabel", "chip", "note", "src"))
    c.text(scene, "big", "", LIMITS["ductyear.big"])


def check_eyetiers(scene, c):
    """When to get help: an eye-chart blue board with two or three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line."""
    _ka_texts(scene, c, "eyetiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["eyetiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "now", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["eyetiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["eyetiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in EYETIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(EYETIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["eyetiers.text"])


def check_tissuerefs(scene, c):
    """The sources: a headline, a checked tag, cards with a teardrop number badge that rise in at their beats; a chip at chipAt."""
    _ka_texts(scene, c, "tissuerefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["tissuerefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["tissuerefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["tissuerefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_eyecard(scene, c):
    """The closing teal card; under it a dad (man) dabs the baby girl's (bow) eye with a cotton ball while little hearts float up."""
    c.text(scene, "tag", "", LIMITS["eyecard.tag"])
    _items(scene, c, "lines", LIMITS["eyecard.lines"], LIMITS["eyecard.line"], "*amber* markup")


# ---------- Dad Lesson #24 (ep224, Myth or fact? bigkis para sa pusod): bigkisq, pusodwhy, holecheck, closeyears, bandstamp, letbe, bulgetier, sashrefs, pusodcard ----------
LETBE_ICONS = ("cry", "nopush", "noband")
BULGETIER_ICONS = ("calendar", "worry", "hard", "vomit")


def check_bigkisq(scene, c):
    """The belief hook: a tag, the belief as a question, a smiling baby girl (bow) lying on a mat while a lola (a woman) wraps a striped cloth band round her tummy, the band's loose end flutters; two empty MYTH / FACT tags drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "bigkisq", ("tag",))
    c.text(scene, "ask", "", LIMITS["bigkisq.ask"])


def check_pusodwhy(scene, c):
    """Why people say it: two panels, the whole baby girl crying with her belly button bump swelling and shrinking, and a dad (man) whose heart thumps with a sweat drop; a note at noteAt."""
    _ka_texts(scene, c, "pusodwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "pusodwhy")


def check_holecheck(scene, c):
    """What the sources say: a whole sitting baby girl (bow, diaper) with a ring on her belly button and a round close-up beside her (two muscle bands with a small gap and a bump that pushes through and back); labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "holecheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "holecheck", src=True)


def check_closeyears(scene, c):
    """It closes on its own: a 0-4 year track with a gap ring that shrinks to a dot as a little baby walks along it; a big percent counts up at countAt; a label; a note at noteAt; a source line."""
    _ka_texts(scene, c, "closeyears", ("title", "note", "src"))
    c.text(scene, "label", "", LIMITS["closeyears.label"])
    if not (isinstance(scene["pct"], int) and 1 <= scene["pct"] <= 100):
        c.error("pct", "must be a whole number from 1 to 100")


def check_bandstamp(scene, c):
    """The verdict: MYTH and FACT tags hang from a striped cloth band and swing in turn until stampAt, then the band snaps, the tags fall and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["bandstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "bandstamp", ("label", "src"))


def check_letbe(scene, c):
    """What to do: a calm sleeping baby girl (bow) breathing slowly on top; rows with moving icons (cry: a bump that grows and settles, nopush: a hand with a cross, noband: a band with a cross); a source line."""
    _ka_texts(scene, c, "letbe", ("title", "src"))
    _tq_rows(scene, c, "rows", "letbe", icons=LETBE_ICONS)


def check_bulgetier(scene, c):
    """When to get help: two or three tiers as cards with a coloured spine and a round icon badge (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'); rows with moving icons; a source line."""
    _ka_texts(scene, c, "bulgetier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["bulgetier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["bulgetier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["bulgetier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in BULGETIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(BULGETIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["bulgetier.text"])


def check_sashrefs(scene, c):
    """The sources: a headline, a checked tag, cards that drop in on a hanging striped ribbon with a knot number badge; a chip at chipAt."""
    _ka_texts(scene, c, "sashrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["sashrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["sashrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["sashrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_pusodcard(scene, c):
    """The closing teal card; under it a dad (man) holds the baby girl (bow) up for a nose-to-nose cuddle while little hearts float up."""
    c.text(scene, "tag", "", LIMITS["pusodcard.tag"])
    _items(scene, c, "lines", LIMITS["pusodcard.lines"], LIMITS["pusodcard.line"], "*amber* markup")


# ---------- Dad Lesson #30 (ep230, Myth or fact? bawal halikan si baby): halikq, halikwhy, halikcheck, halikheal, halikstamp, halikdo, haliktier, halikrefs, halikcard ----------
HALIKDO_ICONS = ("nokiss", "hands", "cover")
HALIKTIER_ICONS = ("blister", "bottle", "sleepy", "lungs")


def check_halikq(scene, c):
    """The belief hook: a tag, the belief as a question; a Christmas room with a swinging parol, a mom (woman) holding the baby girl (bow), a tita (woman) and a tito (man) leaning in with kiss marks floating toward her; two empty gift-tag MYTH / FACT labels swing in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "halikq", ("tag",))
    c.text(scene, "ask", "", LIMITS["halikq.ask"])


def check_halikwhy(scene, c):
    """Why people say it: two panels, the baby girl in the middle of a ring of visitors' faces that take turns leaning in, and a tiny swaddled newborn asleep next to a big adult hand for scale; a note at noteAt."""
    _ka_texts(scene, c, "halikwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "halikwhy")


def check_halikcheck(scene, c):
    """What the sources say: a whole sitting baby girl (bow), dashed lines from her to a round inset of a simple pair of lips with a small cold sore and tiny virus dots that drift (idle); labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "halikcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "halikcheck", src=True)


def check_halikheal(scene, c):
    """When a cold sore spreads: three round stage badges (tingle, paltos, gumaling) on a track; at fillAt a red 'nakakahawa' bar fills across all three over 1.6 s; a label, a note at noteAt and a source line."""
    _ka_texts(scene, c, "halikheal", ("title", "note", "src"))
    c.text(scene, "label", "", LIMITS["halikheal.label"])
    for i, it in enumerate(c.entries(scene, "steps", "", LIMITS["halikheal.steps"])):
        if not isinstance(it, str) or not it.strip():
            c.error(f"steps[{i}]", "must be a short text")
        elif len(it) > LIMITS["halikheal.step"]:
            c.error(f"steps[{i}]", f"must be at most {LIMITS['halikheal.step']} characters")


def check_halikstamp(scene, c):
    """The verdict: two Christmas gift boxes labelled MYTH and FACT shake in turn every 0.5 s until stampAt, then both lids pop off with confetti and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["halikstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "halikstamp", ("label", "src"))


def check_halikdo(scene, c):
    """What to do: a tita (woman) blows a flying kiss from a step away while a dad (man) holds the baby girl (bow); the kiss heart floats over and stops short of her, again every 1.6 s; rows with moving icons (nokiss: crossed-out lips, hands: hands with soap bubbles, cover: a face with a little patch over a lip sore and a fingertip that stops short of it); a source line."""
    _ka_texts(scene, c, "halikdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "halikdo", icons=HALIKDO_ICONS)


def check_haliktier(scene, c):
    """When to get help: one to three ribbon-topped tier cards (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'); rows with round icon badges (blister: a small blister on skin, bottle: a milk bottle pushed away, sleepy: a floppy sleepy baby face, lungs: breath lines with a blue tint); a source line."""
    _ka_texts(scene, c, "haliktier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["haliktier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "now", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["haliktier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["haliktier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in HALIKTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(HALIKTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["haliktier.text"])


def check_halikrefs(scene, c):
    """The sources: a headline, a checked tag, cards that hang in from a string of Christmas lights with a round ornament number badge; a chip at chipAt."""
    _ka_texts(scene, c, "halikrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["halikrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["halikrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["halikrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_halikcard(scene, c):
    """The closing teal card; under it a mom (woman) and a dad (man) with the baby girl (bow) under a parol, little hearts and stars float up."""
    c.text(scene, "tag", "", LIMITS["halikcard.tag"])
    _items(scene, c, "lines", LIMITS["halikcard.lines"], LIMITS["halikcard.line"], "*amber* markup")


# ---------- Dad Lesson #27 (ep227, Myth or fact? dalawang language kay baby): wikaq, wikawhy, wikacheck, wikawords, wikastamp, wikatalk, wikatier, wikarefs, wikacard ----------
WIKATALK_ICONS = ("talk", "bath", "sing")
WIKATIER_ICONS = ("cal18", "cal2y", "lost", "worry")


def check_wikaq(scene, c):
    """The belief hook: a tag, the belief as a question; a dad (man) and a mom (woman) on either side of the baby girl (bow) in a bouncer, each with a speech bubble in a different language (English, Tagalog) that pop in turn while she looks from one to the other; two empty speech-bubble MYTH / FACT tags drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "wikaq", ("tag",))
    c.text(scene, "ask", "", LIMITS["wikaq.ask"])


def check_wikawhy(scene, c):
    """Why people say it: two panels, the whole baby girl with two tangled word bubbles (milk / dede) and a spinning question mark, and a lola (woman) with a sweat drop and a flipping hourglass; a note at noteAt."""
    _ka_texts(scene, c, "wikawhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "wikawhy")


def check_wikacheck(scene, c):
    """What the sources say: a whole sitting baby girl (bow), dashed lines from her to a round inset of one word jar holding blue (English) and yellow (Tagalog) word chips that bob; labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "wikacheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "wikacheck", src=True)


def check_wikawords(scene, c):
    """Words add up: three jars (language 1 + language 2 = total) fill at countAt while their numbers count up over 1.2 s; a label; a note at noteAt; a source line."""
    _ka_texts(scene, c, "wikawords", ("title", "note", "src"))
    c.text(scene, "label", "", LIMITS["wikawords.label"])
    pair = scene.get("pair")
    if not (isinstance(pair, list) and len(pair) == 2):
        c.error("pair", 'must be two objects like {"lang": "English", "n": 25}')
        return
    for i, it in enumerate(pair):
        if not (isinstance(it, dict) and isinstance(it.get("n"), int) and not isinstance(it.get("n"), bool) and 1 <= it["n"] <= 999):
            c.error(f"pair[{i}]", 'must be like {"lang": "English", "n": 25} with n a whole number from 1 to 999')
            continue
        c.text(it, "lang", f"pair[{i}].", LIMITS["wikawords.lang"])


def check_wikastamp(scene, c):
    """The verdict: two big speech bubbles, MYTH and FACT, bob in turn every 0.5 s until stampAt, then both pop and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["wikastamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "wikastamp", ("label", "src"))


def check_wikatalk(scene, c):
    """What to do: a dad (man) reads a picture book to the baby girl (bow) on his lap, a page flips and music notes float up; rows with moving icons (talk: two bubbles, bath: a little tub with bubbles, sing: notes); a source line."""
    _ka_texts(scene, c, "wikatalk", ("title", "src"))
    _tq_rows(scene, c, "rows", "wikatalk", icons=WIKATALK_ICONS)


def check_wikatier(scene, c):
    """When to get help: one to three speech-bubble tier cards with a coloured top band (teal 'kausapin si pedia', amber, red 'emergency agad'); rows with round icon badges (cal18, cal2y, lost: a word bubble fading, worry: a parent with a question mark); a source line."""
    _ka_texts(scene, c, "wikatier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["wikatier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["wikatier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["wikatier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in WIKATIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(WIKATIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["wikatier.text"])


def check_wikarefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a speech-bubble number badge (blue and yellow in turn); a chip at chipAt."""
    _ka_texts(scene, c, "wikarefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["wikarefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["wikarefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["wikarefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_wikacard(scene, c):
    """The closing teal card; under it a mom (woman) holds the baby girl (bow) while a dad (man) leans in, little hearts and letter bubbles float up."""
    c.text(scene, "tag", "", LIMITS["wikacard.tag"])
    _items(scene, c, "lines", LIMITS["wikacard.lines"], LIMITS["wikacard.line"], "*amber* markup")


# ---------- Dad Lesson #31 (ep231, puti sa dila / milk tongue vs oral thrush): dilaq, dilapov, dilavs, dilawipe, dilawhy, dilamom, dilatiers, dilarefs, dilacard ----------
DILAVS_KINDS = ("milk", "thrush")
DILAWHY_ICONS = ("clock", "soap", "feed", "steth")
DILAMOM_ICONS = ("swap", "sore", "both", "clean")
DILATIERS_ICONS = ("patch", "blood", "feed", "diaper", "drymouth", "sick")


def check_dilaq(scene, c):
    """Two-choice hook: a tag, the ask, a whole baby girl (bow) with her mouth open and a dashed leader to a round mouth close-up with a white tongue under a magnifier; two choice tags drop in (0.6, 0.9 s) and wobble; a chip at chipAt."""
    _ka_texts(scene, c, "dilaq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["dilaq.ask"])
    for i, x in enumerate(c.entries(scene, "opts", "", LIMITS["dilaq.opts"])):
        if not isinstance(x, str) or not x.strip() or len(x) > LIMITS["dilaq.opt"]:
            c.error(f"opts[{i}]", f"must be a short choice (up to {LIMITS['dilaq.opt']} characters)")


def check_dilapov(scene, c):
    """The dad moment after a feed: a dad (man, a burp cloth on his shoulder) holds the baby girl (bow) who opens her mouth; at chipAt a dashed leader draws to a round mouth close-up with a white tongue; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["dilapov.name"])
    _ka_texts(scene, c, "dilapov", ("chip", "stop"))


def check_dilavs(scene, c):
    """Side by side: two cards, each a header, a small whole baby face with a leader to a round mouth close-up (milk: a white film on the tongue only; thrush: white spots drop onto the tongue, inner cheeks and lips) and rows at their beats; a source line."""
    _ka_texts(scene, c, "dilavs", ("title", "src"))
    for i, cd in enumerate(c.entries(scene, "cards", "", LIMITS["dilavs.cards"])):
        if not isinstance(cd, dict) or cd.get("kind") not in DILAVS_KINDS:
            c.error(f"cards[{i}]", f"must be an object with a kind from {', '.join(DILAVS_KINDS)}")
            continue
        c.text(cd, "label", f"cards[{i}].", LIMITS["dilavs.label"])
        _items(cd, c, "rows", LIMITS["dilavs.rows"], LIMITS["dilavs.text"], "a short line")


def check_dilawipe(scene, c):
    """The wipe test: two round mouth close-ups; at left.at a cloth on a fingertip wipes the milk tongue and the film fades; at right.at it wipes the thrush mouth, the spots stay and a tiny red dot shows; a label under each; a note at noteAt; a source line."""
    _ka_texts(scene, c, "dilawipe", ("title", "note", "src"))
    for k in ("left", "right"):
        side = scene.get(k)
        if not (isinstance(side, dict) and is_text(side.get("text")) and len(side["text"]) <= LIMITS["dilawipe.text"]):
            c.error(k, f'must be like {{"text": up to {LIMITS["dilawipe.text"]} characters, "at": "c1"}}')


def check_dilawhy(scene, c):
    """What thrush means: seven small baby faces drop in, a ring draws round one at ringAt and the big line pops; rows with a moving icon (clock, soap, feed, steth) at their beats; a source line."""
    _ka_texts(scene, c, "dilawhy", ("title", "big", "src"))
    _tq_rows(scene, c, "rows", "dilawhy", icons=DILAWHY_ICONS)


def check_dilamom(scene, c):
    """Breastfeeding: a mom (woman, long hair) holds the sleeping baby girl (bow), a round swap arrow draws between them, a clean bottle and pacifier sparkle on a shelf; rows with a moving icon (swap, sore, both, clean) at their beats; a source line."""
    _ka_texts(scene, c, "dilamom", ("title", "src"))
    _tq_rows(scene, c, "rows", "dilamom", icons=DILAMOM_ICONS)


def check_dilatiers(scene, c):
    """When to get help: a pink board with one to three tier cards with a coloured left band (talk teal, now amber, er red) and rows with a round bobbing icon badge (patch, blood, feed, diaper, drymouth, sick); a source line."""
    _ka_texts(scene, c, "dilatiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["dilatiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "now", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["dilatiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["dilatiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in DILATIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(DILATIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["dilatiers.text"])


def check_dilarefs(scene, c):
    """The sources: a headline, a checked tag, cards that rise at their beats with a milk-drop number badge that wobbles; a chip at chipAt."""
    _ka_texts(scene, c, "dilarefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["dilarefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["dilarefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["dilarefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_dilacard(scene, c):
    """The closing teal card; under it a dad (man) holds the smiling baby girl (bow) on his shoulder, hearts float up."""
    c.text(scene, "tag", "", LIMITS["dilacard.tag"])
    _items(scene, c, "lines", LIMITS["dilacard.lines"], LIMITS["dilacard.line"], "*amber* markup")


# ---------- Dad Lesson #54 (ep254, Myth or fact? huwag munang bigyan ng itlog at mani, baka magka-allergy): algq, algwhy, algcheck, algday, algstamp, algdo, algtier, algrefs, algcard ----------
ALGDO_ICONS = ("egg", "pb", "nowhole")
ALGDAY_FOODS = ("egg", "nut", "fish", "milk", "wheat")
ALGTIER_ICONS = ("eczema", "hives", "breath")


def check_algq(scene, c):
    """The belief hook: a tag, the belief as a question; a kitchen scene: the whole baby girl (bow) in a high chair, an egg and a peanut jar pop onto her tray one by one under a pulsing question ring; dad (man) stands by; Lola (a woman, grey bun, glasses) beside them, her "baka ma-allergy!" bubble pops at lolaAt; two bib-shaped MYTH / FACT labels drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "algq", ("tag",))
    c.text(scene, "ask", "", LIMITS["algq.ask"])


def check_algwhy(scene, c):
    """Why people say it: two panels at their beats (Lola (woman) holding an old "payo noon" notebook whose page flips as an idle loop; an egg and a peanut jar behind a pulsing shield while a wall calendar sheds pages one by one); a note at noteAt."""
    _ka_texts(scene, c, "algwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "algwhy")


def check_algcheck(scene, c):
    """What the sources say: a month timeline (0, 6, 12 months) where a baby spoon slides to 6 and a green check pops, a dashed amber "late" zone past 12 with a pulsing warning sign; labels with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "algcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "algcheck", src=True)


def check_algday(scene, c):
    """How to start: a key tag; `times` (4 to 8 short day labels); two strips, each a card with a label, one box per day (`slots`: a food icon (egg, nut, fish, milk, wheat) for a new-food day, or 0 for a wait day with a little hourglass) that pop in one by one from the strip's beat, and a note; a closing note at noteAt."""
    _ka_texts(scene, c, "algday", ("title", "tag"))
    c.text(scene, "note", "", LIMITS["algday.closing"], required=False)
    times = scene.get("times")
    if not (isinstance(times, list) and 4 <= len(times) <= 8 and all(isinstance(x, str) and 0 < len(x) <= 6 for x in times)):
        c.error("times", 'must be 4 to 8 short day labels (up to 6 characters), like ["Day 1", "Day 2", "Day 3", "Day 4"]')
        times = None
    for i, it in enumerate(c.entries(scene, "strips", "", LIMITS["algday.strips"])):
        if not isinstance(it, dict):
            c.error(f"strips[{i}]", 'must be an object like {"label": "Isa-isa muna", "slots": ["egg", 0, "nut", 0], "note": "...", "at": "c0"}')
            continue
        c.text(it, "label", f"strips[{i}].", LIMITS["algday.label"])
        c.text(it, "note", f"strips[{i}].", LIMITS["algday.note"], required=False)
        d = it.get("slots")
        if not (isinstance(d, list) and all(x == 0 or x in ALGDAY_FOODS for x in d) and times and len(d) == len(times)):
            c.error(f"strips[{i}].slots", f"must be one entry per day label: a food ({', '.join(ALGDAY_FOODS)}) or 0 (a wait day)")


def check_algstamp(scene, c):
    """The verdict: two bibs labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["algstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "algstamp", ("label", "src"))


def check_algdo(scene, c):
    """How to prepare: dad (man) holds the whole baby girl (bow) beside a little table with a bowl; at boomAt a whole peanut drops beside the bowl, a red "choking!" tag pops and the peanut shakes; rows with moving icons (egg: a cooked egg half, pb: a peanut butter jar with a spoon, nowhole: a whole peanut with a pulsing red cross) and a source line."""
    _ka_texts(scene, c, "algdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "algdo", icons=ALGDO_ICONS)


def check_algtier(scene, c):
    """When to get help: one to three cards (a teal striped band for talking to the pedia first, an amber one for stop and pedia right away, a red one for emergency), each with a mono label and rows at their beats with a round badge whose icon moves (eczema: a baby face with dry patches, hives: a baby face with red bumps, breath: a baby face with a red throat ring) and a source line per card."""
    _ka_texts(scene, c, "algtier", ("title",))
    for g, grp in enumerate(c.entries(scene, "groups", "", LIMITS["algtier.groups"])):
        if not isinstance(grp, dict):
            c.error(f"groups[{g}]", 'must be an object like {"label": "PEDIA AGAD", "tone": "red", "rows": [...]}')
            continue
        c.text(grp, "label", f"groups[{g}].", LIMITS["algtier.label"])
        c.text(grp, "src", f"groups[{g}].", LIMITS["algtier.src"], required=False)
        if grp.get("tone") not in (None, "red", "teal", "amber"):
            c.error(f"groups[{g}].tone", "must be red, amber or teal")
        _tq_rows(grp, c, "rows", "algtier", icons=ALGTIER_ICONS)


def check_algrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide up at their beats with a round egg badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "algrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["algrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["algrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["algrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_algcard(scene, c):
    """The closing teal card; under it dad (man) holds the whole baby girl (bow) beside a high chair with a little bowl on its tray; hearts float up."""
    c.text(scene, "tag", "", LIMITS["algcard.tag"])
    _items(scene, c, "lines", LIMITS["algcard.lines"], LIMITS["algcard.line"], "*amber* markup")


# ---------- Dad Lesson #51 (ep251, Myth or fact? huwag ilabas si baby sa tanghaling tapat): tgtq, tgtwhy, tgtcheck, tgthours, tgtstamp, tgtdo, tgttier, tgtrefs, tgtcard ----------
TGTDO_ICONS = ("shade", "hat", "noblanket")
TGTTIER_ICONS = ("cream", "burn", "severe", "faint")


def check_tgtq(scene, c):
    """The belief hook: a tag, the belief as a question; a noon scene: a window with a sun whose four ray groups light up one by one and a wall clock at twelve with a pulsing ring; dad (man) holds the whole baby girl (bow); Lola (a woman, grey bun, glasses) beside them, her "tirik ang araw!" bubble pops at lolaAt; two parasol-topped MYTH / FACT labels drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "tgtq", ("tag",))
    c.text(scene, "ask", "", LIMITS["tgtq.ask"])


def check_tgtwhy(scene, c):
    """Why people say it: two panels at their beats (Lola (woman) fanning herself under a blazing sun with a pulsing sweat drop; the whole baby girl (bow) in a hooded stroller while four heat waves drop in over her and a question mark bobs); a note at noteAt."""
    _ka_texts(scene, c, "tgtwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "tgtwhy")


def check_tgtcheck(scene, c):
    """What the sources say: a sun sends ray dashes down onto a thick "adult" and a thin "baby" skin swatch whose top glows pink; labels with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "tgtcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "tgtcheck", src=True)


def check_tgthours(scene, c):
    """Times of day: a key tag; `times` (4 to 8 short time labels); two strips, each a card with a label, one box per time (`slots`, 1 = shade time: a parasol on a warm box, 0 = a faded sun) that pop in one by one from the strip's beat, and a note; a closing note at noteAt."""
    _ka_texts(scene, c, "tgthours", ("title", "tag"))
    c.text(scene, "note", "", LIMITS["tgthours.closing"], required=False)
    times = scene.get("times")
    if not (isinstance(times, list) and 4 <= len(times) <= 8 and all(isinstance(x, str) and 0 < len(x) <= 6 for x in times)):
        c.error("times", 'must be 4 to 8 short time labels (up to 6 characters), like ["6AM", "8AM", "10AM", "12NN", "2PM", "4PM"]')
        times = None
    for i, it in enumerate(c.entries(scene, "strips", "", LIMITS["tgthours.strips"])):
        if not isinstance(it, dict):
            c.error(f"strips[{i}]", 'must be an object like {"label": "Under 6 months", "slots": [1, 1, 1, 1, 1, 1], "note": "...", "at": "c0"}')
            continue
        c.text(it, "label", f"strips[{i}].", LIMITS["tgthours.label"])
        c.text(it, "note", f"strips[{i}].", LIMITS["tgthours.note"], required=False)
        d = it.get("slots")
        if not (isinstance(d, list) and all(x in (0, 1) for x in d) and times and len(d) == len(times)):
            c.error(f"strips[{i}].slots", "must be one 0 / 1 per time label (1 = a shade time)")


def check_tgtstamp(scene, c):
    """The verdict: two parasols labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["tgtstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "tgtstamp", ("label", "src"))


def check_tgtdo(scene, c):
    """What to do: dad (man) holds the whole baby girl (bow) beside a little sun half behind a cloud; at boomAt a "UV lusot!" tag pops as rays dash through the cloud and the sun shakes; rows with moving icons (shade: a parasol, hat: a wide-brim sun hat, noblanket: a stroller covered by a blanket with a pulsing red cross) and a source line."""
    _ka_texts(scene, c, "tgtdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "tgtdo", icons=TGTDO_ICONS)


def check_tgttier(scene, c):
    """When to get help: one or two cards (a teal striped band for talking to the pedia, a red one for pedia right away), each with a mono label and rows at their beats with a round badge whose icon moves (cream, burn, severe, faint) and a source line per card."""
    _ka_texts(scene, c, "tgttier", ("title",))
    for g, grp in enumerate(c.entries(scene, "groups", "", LIMITS["tgttier.groups"])):
        if not isinstance(grp, dict):
            c.error(f"groups[{g}]", 'must be an object like {"label": "PEDIA AGAD", "tone": "red", "rows": [...]}')
            continue
        c.text(grp, "label", f"groups[{g}].", LIMITS["tgttier.label"])
        c.text(grp, "src", f"groups[{g}].", LIMITS["tgttier.src"], required=False)
        if grp.get("tone") not in (None, "red", "teal"):
            c.error(f"groups[{g}].tone", "must be red or teal")
        _tq_rows(grp, c, "rows", "tgttier", icons=TGTTIER_ICONS)


def check_tgtrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide up at their beats with a round sun badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "tgtrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["tgtrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["tgtrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["tgtrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_tgtcard(scene, c):
    """The closing teal card; under it dad (man) holds the whole baby girl (bow) beside a hooded stroller and a parasol; hearts float up."""
    c.text(scene, "tag", "", LIMITS["tgtcard.tag"])
    _items(scene, c, "lines", LIMITS["tgtcard.lines"], LIMITS["tgtcard.line"], "*amber* markup")


# ---------- Dad Lesson #48 (ep248, Myth or fact? ilang araw nang hindi dumudumi si baby, tibi na 'yan): tbiq, tbiwhy, tbicheck, tbivs, tbistamp, tbido, tbitier, tbirefs, tbicard ----------
TBIDO_ICONS = ("soft", "feed", "weigh")
TBITIER_ICONS = ("young", "hard", "week", "blood", "pain", "sick")


def check_tbiq(scene, c):
    """The belief hook: a tag, the belief as a question; a wall "pupu log" where a clean diaper drops into each of four day boxes and day 4 gets a pulsing ring; dad (man) holds the whole baby girl (bow); Lola (a woman, grey bun, glasses) beside them, her "tibi na 'yan!" bubble pops at lolaAt; two diaper-shaped MYTH / FACT labels drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "tbiq", ("tag",))
    c.text(scene, "ask", "", LIMITS["tbiq.ask"])


def check_tbiwhy(scene, c):
    """Why people say it: two panels at their beats (dad (man) with a hand on his tummy beside a one-day calendar page and a pulsing sweat drop; Lola (woman) looking at the whole baby girl on her back in a diaper while four clean diapers drop into a row); a note at noteAt."""
    _ka_texts(scene, c, "tbiwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "tbiwhy")


def check_tbicheck(scene, c):
    """What the sources say: an upside-down milk bottle drips milk drops into a big funnel while only a tiny crumb falls out into a diaper; labels with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "tbicheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "tbicheck", src=True)


def check_tbivs(scene, c):
    """Two feeding types side by side: an "example only" tag; two week strips, each a card with a label, seven day boxes (1 = a used diaper, 0 = a faded clean one) that pop in one by one from the strip's beat, and a note; a closing note at noteAt."""
    _ka_texts(scene, c, "tbivs", ("title", "tag"))
    c.text(scene, "note", "", LIMITS["tbivs.closing"], required=False)
    for i, it in enumerate(c.entries(scene, "strips", "", LIMITS["tbivs.strips"])):
        if not isinstance(it, dict):
            c.error(f"strips[{i}]", 'must be an object like {"label": "Breastfed", "days": [0, 0, 1, 0, 0, 0, 1], "note": "...", "at": "c0"}')
            continue
        c.text(it, "label", f"strips[{i}].", LIMITS["tbivs.label"])
        c.text(it, "note", f"strips[{i}].", LIMITS["tbivs.note"], required=False)
        d = it.get("days")
        if not (isinstance(d, list) and len(d) == 7 and all(x in (0, 1) for x in d)):
            c.error(f"strips[{i}].days", "must be seven 0 / 1 values (1 = a poop day)")


def check_tbistamp(scene, c):
    """The verdict: two diapers labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["tbistamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "tbistamp", ("label", "src"))


def check_tbido(scene, c):
    """What to check: dad (man) holds the whole baby girl (bow) beside a used diaper on a changing mat that shakes as a "BOOM!" burst pops at boomAt; rows with moving icons (soft: a squishy poop swirl, feed: a milk drop with a heart, weigh: a baby scale whose needle swings) and a source line."""
    _ka_texts(scene, c, "tbido", ("title", "src"))
    _tq_rows(scene, c, "rows", "tbido", icons=TBIDO_ICONS)


def check_tbitier(scene, c):
    """When to get help: one or two cards (a teal striped band for talking to the pedia, a red one for pedia right away), each with a mono label and rows at their beats with a round badge whose icon moves (young, hard, week, blood, pain, sick) and a source line per card."""
    _ka_texts(scene, c, "tbitier", ("title",))
    for g, grp in enumerate(c.entries(scene, "groups", "", LIMITS["tbitier.groups"])):
        if not isinstance(grp, dict):
            c.error(f"groups[{g}]", 'must be an object like {"label": "PEDIA AGAD", "tone": "red", "rows": [...]}')
            continue
        c.text(grp, "label", f"groups[{g}].", LIMITS["tbitier.label"])
        c.text(grp, "src", f"groups[{g}].", LIMITS["tbitier.src"], required=False)
        if grp.get("tone") not in (None, "red", "teal"):
            c.error(f"groups[{g}].tone", "must be red or teal")
        _tq_rows(grp, c, "rows", "tbitier", icons=TBITIER_ICONS)


def check_tbirefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide up at their beats with a round diaper badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "tbirefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["tbirefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["tbirefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["tbirefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_tbicard(scene, c):
    """The closing teal card; under it dad (man) holds the whole baby girl (bow) beside a stack of clean diapers and a wipes box; hearts float up."""
    c.text(scene, "tag", "", LIMITS["tbicard.tag"])
    _items(scene, c, "lines", LIMITS["tbicard.lines"], LIMITS["tbicard.line"], "*amber* markup")


# ---------- Dad Lesson #45 (ep245, Myth or fact? malamig ang kamay ni baby, nilalamig siya): lmgq, lmgwhy, lmgcheck, lmgfeel, lmgstamp, lmgdo, lmgtier, lmgrefs, lmgcard ----------
LMGFEEL_ICONS = ("neck", "sweat")
LMGDO_ICONS = ("layer", "hat", "less")
LMGTIER_ICONS = ("lips", "breath", "stay", "worry")


def check_lmgq(scene, c):
    """The belief hook: a tag, the belief as a question; Lola (a woman, grey bun, glasses) touches the hand of the whole baby girl (bow) held by dad (man), a little snowflake pulses over the hand while Lola holds up a knitted bonnet; two mitten MYTH / FACT labels drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "lmgq", ("tag",))
    c.text(scene, "ask", "", LIMITS["lmgq.ask"])


def check_lmgwhy(scene, c):
    """Why people say it: two panels at their beats (a close-up round inset of the baby girl's tiny hand in an adult hand with a snowflake that pulses; the whole baby girl in a crib piled with a bonnet, mittens, socks and a thick blanket that drop on one by one); a note at noteAt."""
    _ka_texts(scene, c, "lmgwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "lmgwhy")


def check_lmgcheck(scene, c):
    """What the sources say: the whole baby girl (bow) lying on her back in a light onesie; her hands and feet glow pale blue, then warm back to pink as her arms and legs wiggle; labels with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "lmgcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "lmgcheck", src=True)


def check_lmgfeel(scene, c):
    """How to check: dad (man) holds the whole baby girl (bow); his free hand touches her hand (a red X), then slides to her chest and the back of her neck (a teal check, warm rings pulse); rows with moving icons (neck: a hand on a nape, sweat: a drop and a flushed cheek) and a source; a note at noteAt."""
    _ka_texts(scene, c, "lmgfeel", ("title", "note"))
    for i, it in enumerate(c.entries(scene, "rows", "", LIMITS["lmgfeel.rows"])):
        if not isinstance(it, dict):
            c.error(f"rows[{i}]", 'must be an object like {"icon": "neck", "text": "...", "src": "NHS", "at": "c1"}')
            continue
        if it.get("icon") not in LMGFEEL_ICONS:
            c.error(f"rows[{i}].icon", f"must be one of {', '.join(LMGFEEL_ICONS)}")
        c.text(it, "text", f"rows[{i}].", LIMITS["lmgfeel.text"])
        c.text(it, "src", f"rows[{i}].", LIMITS["lmgfeel.src"], required=False)


def check_lmgstamp(scene, c):
    """The verdict: two tiny mittens labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["lmgstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "lmgstamp", ("label", "src"))


def check_lmgdo(scene, c):
    """What to do: dad (man) in a T-shirt and the whole baby girl (bow) in a onesie plus one light layer stand side by side under a little "+1" tag; a bonnet hops off her head; rows with moving icons (layer: a shirt plus one, hat: a bonnet crossed out, less: a sweaty layer lifting off) and a source line."""
    _ka_texts(scene, c, "lmgdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "lmgdo", icons=LMGDO_ICONS)


def check_lmgtier(scene, c):
    """When to get help: one or two cards (a red striped band for emergency, a teal one for the pedia), each with a mono label and rows at their beats with a round badge whose icon moves (lips, breath, stay, worry) and a source line per card."""
    _ka_texts(scene, c, "lmgtier", ("title",))
    for g, grp in enumerate(c.entries(scene, "groups", "", LIMITS["lmgtier.groups"])):
        if not isinstance(grp, dict):
            c.error(f"groups[{g}]", 'must be an object like {"label": "EMERGENCY AGAD", "tone": "red", "rows": [...]}')
            continue
        c.text(grp, "label", f"groups[{g}].", LIMITS["lmgtier.label"])
        c.text(grp, "src", f"groups[{g}].", LIMITS["lmgtier.src"], required=False)
        if grp.get("tone") not in (None, "red", "teal"):
            c.error(f"groups[{g}].tone", "must be red or teal")
        _tq_rows(grp, c, "rows", "lmgtier", icons=LMGTIER_ICONS)


def check_lmgrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide up at their beats with a round mitten badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "lmgrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["lmgrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["lmgrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["lmgrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_lmgcard(scene, c):
    """The closing teal card; under it dad (man) holds the whole baby girl (bow) in a light onesie, no bonnet, and touches the back of her neck; a desk fan turns beside them; hearts float up."""
    c.text(scene, "tag", "", LIMITS["lmgcard.tag"])
    _items(scene, c, "lines", LIMITS["lmgcard.lines"], LIMITS["lmgcard.line"], "*amber* markup")


# ---------- Dad Lesson #42 (ep242, Myth or fact? huwag patayuin si baby, magiging sakang): skgq, skgwhy, skgcheck, skgage, skgstamp, skgdo, skgtier, skgrefs, skgcard ----------
SKGDO_ICONS = ("brace", "wrap", "frog")
SKGTIER_ICONS = ("curve", "worse", "three", "short")


def check_skgq(scene, c):
    """The belief hook: a tag, the belief as a question; a living room where Lola (a woman, grey bun, glasses) in a rocking chair wags a finger and dad (man) kneels holding the whole baby girl (bow) standing on his lap, her bowed legs wobbling; two shoe-tag MYTH / FACT labels drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "skgq", ("tag",))
    c.text(scene, "ask", "", LIMITS["skgq.ask"])


def check_skgwhy(scene, c):
    """Why people say it: two panels at their beats (two adult hands hold the whole baby girl standing while a dashed curve guide beside her bowed legs pulses; Lola (woman) points at the standing baby girl with a "sakang?" bubble that pulses); a note at noteAt."""
    _ka_texts(scene, c, "skgwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "skgwhy")


def check_skgcheck(scene, c):
    """What the sources say: a round womb inset with the baby girl (bow) curled up, legs folded, rocking gently; an arrow to the toddler girl stepping on a floor line beside footprints; labels with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "skgcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "skgcheck", src=True)


def check_skgage(scene, c):
    """The normal stages: an age track with two or three stops; at each stop's beat a pair of legs pops up (bowed, then knock-kneed for the last, or "legs": bow / knock / straight) and the toddler girl (bow) walks to it; cards with an age chip, text and a source; a note at noteAt."""
    _ka_texts(scene, c, "skgage", ("title", "note"))
    for i, st in enumerate(c.entries(scene, "stops", "", LIMITS["skgage.stops"])):
        if not isinstance(st, dict):
            c.error(f"stops[{i}]", 'must be an object like {"age": "0-18 mo", "text": "...", "src": "NHS", "at": "c0"}')
            continue
        c.text(st, "age", f"stops[{i}].", LIMITS["skgage.age"])
        c.text(st, "text", f"stops[{i}].", LIMITS["skgage.text"])
        c.text(st, "src", f"stops[{i}].", LIMITS["skgage.src"], required=False)
        if st.get("legs") not in (None, "bow", "knock", "straight"):
            c.error(f"stops[{i}].legs", "must be bow, knock or straight")


def check_skgstamp(scene, c):
    """The verdict: two baby shoes labelled MYTH and FACT hang from a clothesline and swing in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["skgstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "skgstamp", ("label", "src"))


def check_skgdo(scene, c):
    """What to avoid and do: dad (man) at a changing table swaddles the baby girl (bow) with her legs bent up and out, her feet kicking gently; rows with moving icons (brace: a leg brace crossed out, wrap: legs wrapped straight and tight crossed out, frog: legs bent up and out with a check); a source line."""
    _ka_texts(scene, c, "skgdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "skgdo", icons=SKGDO_ICONS)


def check_skgtier(scene, c):
    """When to see the pedia: one card with a striped teal top band and a mono label; one to four rows at their beats with a rounded-square badge whose icon moves (curve, worse, three, short); a source line."""
    _ka_texts(scene, c, "skgtier", ("title", "label", "src"))
    _tq_rows(scene, c, "rows", "skgtier", icons=SKGTIER_ICONS)


def check_skgrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide up at their beats with a round footprint badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "skgrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["skgrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["skgrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["skgrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_skgcard(scene, c):
    """The closing teal card; under it dad (man) bends to hold the hands of the toddler girl (bow) as she steps, her legs swinging; hearts float up."""
    c.text(scene, "tag", "", LIMITS["skgcard.tag"])
    _items(scene, c, "lines", LIMITS["skgcard.lines"], LIMITS["skgcard.line"], "*amber* markup")


# ---------- Dad Lesson #39 (ep239, Myth or fact? bawal magpadede kapag may sakit si Mommy): sakq, sakwhy, sakcheck, sakshield, sakstamp, sakdo, saktier, sakrefs, sakcard ----------
SAKSHIELD_ICONS = ("shield", "fever")
SAKDO_ICONS = ("wash", "mask", "pump", "ask")
SAKTIER_ICONS = ("worry", "fever", "nofeed", "wake")


def check_sakq(scene, c):
    """The belief hook: a tag, the belief as a question; a rainy window, a sniffly mom (woman, red nose, tissue) holding the whole baby girl (bow) with little germs drifting by, Lola (a woman, grey bun, glasses) raising a wagging finger; two empty MYTH / FACT tags swing in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "sakq", ("tag",))
    c.text(scene, "ask", "", LIMITS["sakq.ask"])


def check_sakwhy(scene, c):
    """Why people say it: two panels at their beats (mom (woman) holding the whole baby girl close while two germs bounce near them and a heart floats; Lola (woman) telling mom (woman) with a speech bubble holding a milk drop, a germ and a ? that pulses); a note at noteAt."""
    _ka_texts(scene, c, "sakwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "sakwhy")


def check_sakcheck(scene, c):
    """What the sources say: mom (woman) holding the whole baby girl (bow), dashed lines to a round inset with a big milk drop (antibodies inside) where a germ flies in and bounces off (from 0.8 s, every 1.4 s); labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "sakcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "sakcheck", src=True)


def check_sakshield(scene, c):
    """The bonus: exactly two cards at their beats (shield: the baby girl's whole face inside a ring of antibodies that turns while a germ bounces off; fever: mom (woman, red nose) with a thermometer still holding the baby girl, a heart pulsing), each with a source chip; a note at noteAt."""
    _ka_texts(scene, c, "sakshield", ("title", "note"))
    _tq_rows(scene, c, "items", "sakshield", icons=SAKSHIELD_ICONS, src=True)


def check_sakstamp(scene, c):
    """The verdict: two milk-drop tags labelled MYTH and FACT hang from a line on pegs and swing in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["sakstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "sakstamp", ("label", "src"))


def check_sakdo(scene, c):
    """How to do it: mom (woman) in a face mask holds the whole baby girl (bow) beside a table with a soap pump, bubbles rising (idle); rows with moving icons (wash: water drips over hands under a tap, mask: a face mask that bobs, pump: a bottle of mom's milk handed over that sways, ask: a speech bubble with a stethoscope and ? that pulses); a source line."""
    _ka_texts(scene, c, "sakdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "sakdo", icons=SAKDO_ICONS)


def check_saktier(scene, c):
    """When to get help: one to three cards with a coloured top band (teal talk, amber now, red er) with a mono label; rows with a round badge whose icon wiggles (worry, fever, nofeed, wake); a source line."""
    _ka_texts(scene, c, "saktier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["saktier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["saktier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["saktier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in SAKTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(SAKTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["saktier.text"])


def check_sakrefs(scene, c):
    """The sources: a headline, a checked tag, cards that drop in from above at their beats with a round milk-drop badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "sakrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["sakrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["sakrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["sakrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_sakcard(scene, c):
    """The closing teal card; under it mom (woman) holding the whole baby girl (bow) beside dad (man) with his arm around them, hearts float up."""
    c.text(scene, "tag", "", LIMITS["sakcard.tag"])
    _items(scene, c, "lines", LIMITS["sakcard.lines"], LIMITS["sakcard.line"], "*amber* markup")


# ---------- Dad Lesson #36 (ep236, Myth or fact? dede sa bote nang nakahiga): tngq, tngwhy, tngcheck, tngrisk, tngstamp, tnghold, tngtier, tngrefs, tngcard ----------
TNGRISK_ICONS = ("choke", "prop")
TNGHOLD_ICONS = ("semi", "tilt", "noprop", "sleep")
TNGTIER_ICONS = ("cry", "fever", "ear", "worry")


def check_tngq(scene, c):
    """The belief hook: a tag, the belief as a question; night with a moon and twinkling stars, a dad (man) sitting on a mat feeds the whole baby girl (bow) lying flat with a bottle, Lola (a woman, grey bun, glasses) beside them points at her own ear with a wagging finger; two empty ear-shaped MYTH / FACT tags swing in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "tngq", ("tag",))
    c.text(scene, "ask", "", LIMITS["tngq.ask"])


def check_tngwhy(scene, c):
    """Why people say it: two panels at their beats (a whole baby girl lying flat with a bottle while a milk drop slides down her cheek toward her ear, again and again; Lola (woman) telling mom (woman) with a speech bubble that pulses); a note at noteAt."""
    _ka_texts(scene, c, "tngwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "tngwhy")


def check_tngcheck(scene, c):
    """What the sources say: the whole baby girl (bow) lying flat with a bottle, dashed lines to a round inset with a doodle ear and a little bendy straw from the throat side to the ear where milk drops travel (from 0.8 s, every 1.2 s); labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "tngcheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "tngcheck", src=True)


def check_tngrisk(scene, c):
    """More risk: exactly two cards at their beats (choke: a baby girl lying flat with a bottle under a pulsing warning sign; prop: a bottle propped on a rolled blanket next to a baby girl with nobody near, a red X draws over it 0.4 s after the card), each with a source chip; a note at noteAt."""
    _ka_texts(scene, c, "tngrisk", ("title", "note"))
    _tq_rows(scene, c, "items", "tngrisk", icons=TNGRISK_ICONS, src=True)


def check_tngstamp(scene, c):
    """The verdict: two tags labelled MYTH and FACT hang from a line like laundry on pegs and swing in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["tngstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "tngstamp", ("label", "src"))


def check_tnghold(scene, c):
    """How to do it: a dad (man) sits on a chair holding the baby girl (bow) semi-upright in the crook of his arm with the bottle tipped, a dashed angle arc beside her; bubbles rise in the bottle (idle); rows with moving icons (semi: a semi-upright baby, tilt: a tipped bottle with milk over the nipple, noprop: a propped bottle with a red X, sleep: a bottle left in a little bed under a moon, a red X that bobs); a source line."""
    _ka_texts(scene, c, "tnghold", ("title", "src"))
    _tq_rows(scene, c, "rows", "tnghold", icons=TNGHOLD_ICONS)


def check_tngtier(scene, c):
    """When to get help: one to three cards with a wavy top edge (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad') with a mono label; rows with a round badge whose icon wiggles (cry, fever, ear, worry); a source line."""
    _ka_texts(scene, c, "tngtier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["tngtier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["tngtier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["tngtier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in TNGTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(TNGTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["tngtier.text"])


def check_tngrefs(scene, c):
    """The sources: a headline, a checked tag, cards that drop in from above at their beats with a little round ear badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "tngrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["tngrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["tngrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["tngrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_tngcard(scene, c):
    """The closing teal card; under it a dad (man) feeding the baby girl (bow) semi-upright with a bottle beside a mom (woman), musical notes and hearts float up."""
    c.text(scene, "tag", "", LIMITS["tngcard.tag"])
    _items(scene, c, "lines", LIMITS["tngcard.lines"], LIMITS["tngcard.line"], "*amber* markup")


# ---------- Dad Lesson #33 (ep233, Myth or fact? cereal sa dede para mahimbing): cerq, cerwhy, cercheck, cerrisk, cerstamp, cerdo, certier, cerrefs, cercard ----------
CERRISK_ICONS = ("choke", "weight")
CERDO_ICONS = ("milk", "more", "spoon", "sit")
CERTIER_ICONS = ("reflux", "cal", "worry", "spoon")


def check_cerq(scene, c):
    """The belief hook: a tag, the belief as a question; night with a moon and twinkling stars, Lola (a woman, grey bun) tips a cereal box over a bottle on a little table while cereal bits drop in, a dad (man) holds the awake baby girl (bow); two empty bottle-shaped MYTH / FACT labels drop in at optsAt. Never shows the verdict."""
    _ka_texts(scene, c, "cerq", ("tag",))
    c.text(scene, "ask", "", LIMITS["cerq.ask"])


def check_cerwhy(scene, c):
    """Why people say it: two panels at their beats (a big bottle with thick cereal bits that bob and an arrow to a sleeping sitting baby girl; a tired mom (woman) and dad (man) under a wall clock whose minute hand turns); a note at noteAt."""
    _ka_texts(scene, c, "cerwhy", ("title", "note"))
    _tq_rows(scene, c, "rows", "cerwhy")


def check_cercheck(scene, c):
    """What the sources say: night, a crib with the whole baby girl (bow) lying awake beside a lumpy bottle, dashed lines to a round clock inset whose minute hand turns; labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt."""
    _ka_texts(scene, c, "cercheck", ("title", "blank"))
    _tq_rows(scene, c, "rows", "cercheck", src=True)


def check_cerrisk(scene, c):
    """Why not: exactly two risk cards at their beats (choke: a sitting baby girl beside a lumpy bottle under a pulsing warning sign; weight: a baby girl on a baby scale whose needle swings into the red), each with a source chip; a note at noteAt."""
    _ka_texts(scene, c, "cerrisk", ("title", "note"))
    _tq_rows(scene, c, "items", "cerrisk", icons=CERRISK_ICONS, src=True)


def check_cerstamp(scene, c):
    """The verdict: two bottles labelled MYTH and FACT shake in turn every 0.5 s until stampAt, then tip away with a milk splash and a round stamp lands; a label at labelAt and a source line."""
    c.text(scene, "ask", "", LIMITS["cerstamp.ask"])
    if scene["verdict"] not in ("MYTH", "FACT"):
        c.error("verdict", 'must be "MYTH" or "FACT"')
    _ka_texts(scene, c, "cerstamp", ("label", "src"))


def check_cerdo(scene, c):
    """What to do: a baby girl (bow) in a high chair with a bottle on the tray, a dad (man) brings a spoon toward her and back while she opens her mouth (idle); rows with moving icons (milk: a bottle and a check, more: a bottle and a milk drop with a plus, spoon: a 6 calendar and a spoon, sit: a sitting baby on a straight dashed line); a source line."""
    _ka_texts(scene, c, "cerdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "cerdo", icons=CERDO_ICONS)


def check_certier(scene, c):
    """When to get help: one to three side-striped cards (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad') with a mono label; rows with a rounded-square badge whose icon nods (reflux, cal, worry, spoon); a source line."""
    _ka_texts(scene, c, "certier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["certier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["certier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["certier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in CERTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(CERTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["certier.text"])


def check_cerrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in from the right with a little bottle badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "cerrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["cerrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["cerrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["cerrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_cercard(scene, c):
    """The closing teal card; under it a moon and stars, a mom (woman) holding the sleeping baby girl (bow) beside a dad (man), hearts float up."""
    c.text(scene, "tag", "", LIMITS["cercard.tag"])
    _items(scene, c, "lines", LIMITS["cercard.lines"], LIMITS["cercard.line"], "*amber* markup")


# ---------- Dad Lesson #32 (ep232, sapat ba ang dede / is baby getting enough milk): sapatq, sapatpov, sapatcue, sapatfeed, sapatdiaper, sapatweigh, sapattiers, sapatrefs, sapatcard ----------
SAPATCUE_ICONS = ("hand", "turn", "lips", "fist")
SAPATFEED_ICONS = ("clock", "moon", "ear")
SAPATWEIGH_ICONS = ("dip", "flag", "steth")
SAPATTIERS_ICONS = ("chat", "diaper", "scale", "bottle", "drymouth", "spot", "sleepy")


def _sp_int(c, d, key, where, low, high):
    v = d.get(key, 0)
    if not (isinstance(v, int) and not isinstance(v, bool) and low <= v <= high):
        c.error(f"{where}{key}", f"must be a whole number from {low} to {high}")
        return 0
    return v


def check_sapatq(scene, c):
    """Hook: a tag, the ask, a hungry baby girl (bow, round open mouth) beside a tall milk gauge that fills (0.4-1.2 s) under a bobbing "?"; three check tags drop in (0.6, 0.9, 1.2 s); a chip at chipAt."""
    _ka_texts(scene, c, "sapatq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["sapatq.ask"])
    for i, x in enumerate(c.entries(scene, "checks", "", LIMITS["sapatq.checks"])):
        if not isinstance(x, str) or not x.strip() or len(x) > LIMITS["sapatq.check"]:
            c.error(f"checks[{i}]", f"must be a short tag (up to {LIMITS['sapatq.check']} characters)")


def check_sapatpov(scene, c):
    """The dad moment at night: a window with a moon, a wall clock at 3 AM whose minute hand turns, a dad (man) rocking the baby girl (bow); a thought bubble's dots drop in before chipAt; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["sapatpov.name"])
    _ka_texts(scene, c, "sapatpov", ("chip", "stop"))


def check_sapatcue(scene, c):
    """Hunger cues: a 2x2 grid of tiles with a moving doodle (hand, turn, lips, fist) at their beats; a red late-sign banner at lateAt; a dashed fullness strip with chips at fullAt; a source line."""
    _ka_texts(scene, c, "sapatcue", ("title", "late", "src"))
    _tq_rows(scene, c, "cues", "sapatcue", icons=SAPATCUE_ICONS)
    if "full" in scene:
        for i, x in enumerate(c.entries(scene, "full", "", LIMITS["sapatcue.full"])):
            if not isinstance(x, str) or not x.strip() or len(x) > LIMITS["sapatcue.chip"]:
                c.error(f"full[{i}]", f"must be a short chip (up to {LIMITS['sapatcue.chip']} characters)")


def check_sapatfeed(scene, c):
    """Feeds a day: a twenty-four-hour dial, ten milk drops drop onto the rim (0.5 s, 0.15 s apart), a hand sweeps from 2.2 s, the big count pops at 2.1 s; rows with a moving icon (clock, moon, ear) at their beats; a source line."""
    _ka_texts(scene, c, "sapatfeed", ("title", "big", "src"))
    _tq_rows(scene, c, "rows", "sapatfeed", icons=SAPATFEED_ICONS)


def check_sapatdiaper(scene, c):
    """Diaper count: two or three day columns; up to six wet diapers (a blue drop) in two rows, then poops (dark, or yellow on a goal column) drop in 0.12 s apart, dashed ones are a maybe (extra); a note per column; a pale-pee chip at peeAt; a source line."""
    _ka_texts(scene, c, "sapatdiaper", ("title", "pee", "src"))
    for i, d in enumerate(c.entries(scene, "days", "", LIMITS["sapatdiaper.days"])):
        if not isinstance(d, dict):
            c.error(f"days[{i}]", 'must be an object like {"label": "Day 5+", "wet": 6, "poop": 3, "goal": true, "note": "...", "at": "c1"}')
            continue
        c.text(d, "label", f"days[{i}].", LIMITS["sapatdiaper.label"])
        c.text(d, "note", f"days[{i}].", LIMITS["sapatdiaper.note"], required=False)
        ex = _sp_int(c, d, "extra", f"days[{i}].", 0, 2)
        _sp_int(c, d, "wet", f"days[{i}].", 0, 6 - ex)
        _sp_int(c, d, "poop", f"days[{i}].", 0, 4 - ex)
        if "goal" in d and not isinstance(d["goal"], bool):
            c.error(f"days[{i}].goal", "must be true or false")


def check_sapatweigh(scene, c):
    """Weight: a baby girl (bow) on a baby scale beside a chart; a dashed birth-weight line, a curve that draws (0.6 s for 1.2 s), dips (the dip label) and climbs back; a flag drops at flagAt with its label; rows with a moving icon (dip, flag, steth); a source line."""
    _ka_texts(scene, c, "sapatweigh", ("title", "dip", "flag", "src"))
    _tq_rows(scene, c, "rows", "sapatweigh", icons=SAPATWEIGH_ICONS)


def check_sapattiers(scene, c):
    """When to get help: one to three ticket cards with a coloured header and a punched hole (talk teal, now amber, er red) and rows with a square icon badge that tilts (chat, diaper, scale, bottle, drymouth, spot, sleepy); a source line."""
    _ka_texts(scene, c, "sapattiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["sapattiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "now", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["sapattiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["sapattiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in SAPATTIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(SAPATTIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["sapattiers.text"])


def check_sapatrefs(scene, c):
    """The sources: a headline, a checked tag, cards that rise at their beats with a little bottle number badge that tips; a chip at chipAt."""
    _ka_texts(scene, c, "sapatrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["sapatrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "CDC", "sub": "cdc.gov", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["sapatrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["sapatrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_sapatcard(scene, c):
    """The closing teal card; under it a mom (woman) holds the sleeping baby girl (bow) beside a dad (man), hearts float up."""
    c.text(scene, "tag", "", LIMITS["sapatcard.tag"])
    _items(scene, c, "lines", LIMITS["sapatcard.lines"], LIMITS["sapatcard.line"], "*amber* markup")


# ---------- Dad Lesson #55 (ep255, bedtime routine and drowsy-not-asleep / nilapag, gising agad): heleq, helepov, helenorm, helesteps, helesame, heledrowsy, helesafe, heletier, helerefs, helecard ----------
HELENORM_ICONS = ("arms", "wave")
HELESTEPS_ICONS = ("bath", "pajama", "story", "dim", "kiss")
HELESAFE_ICONS = ("back", "bottle", "crib")
HELETIER_ICONS = ("crib", "chat", "worry")


def check_heleq(scene, c):
    """Question hook: a tag, a big coral line, a line under it; a night nursery with a moon window and the whole baby girl (bow) wide awake on her back in her crib, two bobbing "!" marks; a chip at chipAt."""
    _ka_texts(scene, c, "heleq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["heleq.big"])
    c.text(scene, "ask", "", LIMITS["heleq.ask"])


def check_helepov(scene, c):
    """The dad moment: two night panels; the dad (man) sways Kyra (bow) asleep in a blanket on his forearm, face clear; at twoAt the same baby wide awake in her crib with bobbing "!" marks; a name tag; a chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["helepov.name"])
    _ka_texts(scene, c, "helepov", ("chip", "stop"))


def check_helenorm(scene, c):
    """Why it's normal: a round inset with the baby girl (bow) asleep, a sleep line that draws itself, wobbly before a "4 mo" flag and even after; rows with icons (arms, wave) at their beats; a source line."""
    _ka_texts(scene, c, "helenorm", ("title", "src"))
    _tq_rows(scene, c, "rows", "helenorm", icons=HELENORM_ICONS)


def check_helesteps(scene, c):
    """Routine steps: a zigzag path of numbered step cards with drawn icons (bath, pajama, story, dim, kiss) that pop in at their beats; a source line."""
    _ka_texts(scene, c, "helesteps", ("title", "src"))
    _tq_rows(scene, c, "steps", "helesteps", icons=HELESTEPS_ICONS)


def check_helesame(scene, c):
    """Same every night: three night cards with the same clock time and the same step dots, a timer ring that fills under a 30-45 min label; pills at their beats; a source line."""
    _ka_texts(scene, c, "helesame", ("title", "src"))
    _tq_rows(scene, c, "items", "helesame")


def check_heledrowsy(scene, c):
    """Drowsy, not asleep: a sleepy meter (gising, antok, tulog) with baby-girl face badges; the needle swings to antok over a crib with a bobbing arrow; the put-down pill at pillAt, the why pill at whyAt; a source line."""
    _ka_texts(scene, c, "heledrowsy", ("title", "why", "src"))
    c.text(scene, "pill", "", LIMITS["heledrowsy.pill"])


def check_helesafe(scene, c):
    """In the crib: a night crib with the whole baby girl (bow) asleep on her back and z's floating up; rows with a drawn icon (back, bottle, crib) and a mark (tone ok: teal check, no: red X); a source line."""
    _ka_texts(scene, c, "helesafe", ("title", "src"))
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["helesafe.items"])):
        if not isinstance(it, dict) or it.get("icon") not in HELESAFE_ICONS or it.get("tone") not in ("no", "ok"):
            c.error(f"items[{i}]", f"must be an object with an icon from {', '.join(HELESAFE_ICONS)} and a tone of no or ok")
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["helesafe.text"])


def check_heletier(scene, c):
    """Red flags: one or two cards with a band (er red, now amber, talk teal) carrying a moon; rows with a round icon badge (crib, chat, worry) that bobs; a tip pill at tipAt with a small crib and a pulsing heart under it; a source line under the title."""
    _ka_texts(scene, c, "heletier", ("title", "tip", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["heletier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["heletier.label"])
        if g.get("tone") not in ("er", "now", "talk"):
            c.error(f"groups[{i}].tone", "must be er, now or talk")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["heletier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in HELETIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(HELETIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["heletier.text"])


def check_helerefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a navy moon badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "helerefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["helerefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["helerefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["helerefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_helecard(scene, c):
    """The closing teal card; under it a night nursery: mom (a woman) reads a book beside dad (a man) next to the crib where the whole baby girl (bow) sleeps on her back; a lamp glows, stars twinkle."""
    c.text(scene, "tag", "", LIMITS["helecard.tag"])
    _items(scene, c, "lines", LIMITS["helecard.lines"], LIMITS["helecard.line"], "*amber* markup")


# ---------- Dad Lesson #53 (ep253, mouthing and small objects / lahat sinusubo ni baby): subq, subpov, subwhy, subbawal, subrules, subbatt, subtier, subrefs, subcard ----------
SUBWHY_ICONS = ("explore", "airway")
SUBBAWAL_ICONS = ("coin", "marble", "ball", "balloon", "cap", "button")
SUBRULES_ICONS = ("label", "sibling", "sofa", "magnet")
SUBBATT_ICONS = ("remote", "key", "thermo", "card", "toy")
SUBTIER_ICONS = ("batt", "air", "blue", "mute")


def check_subq(scene, c):
    """Question hook: a tag, a big coral line, a line under it; the whole baby girl (bow) sitting on a play mat with a toy block at her cheek, toys and a remote around her, a coin that glints and a "?" bubble; a chip at chipAt."""
    _ka_texts(scene, c, "subq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["subq.big"])
    c.text(scene, "ask", "", LIMITS["subq.ask"])


def check_subpov(scene, c):
    """The dad moment: a living room; Kyra (bow) lies smiling on a play mat, fist near her mouth, face clear; a TV remote on the floor beside her with a pulsing glint; the dad (man) sits on the floor under a bobbing thought bubble; a name tag; a chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["subpov.name"])
    _ka_texts(scene, c, "subpov", ("chip", "stop"))


def check_subwhy(scene, c):
    """Why babies mouth things: a round inset of the baby girl's (bow) smiling face with a teether beside her cheek, and a marble that rolls to a narrow straw and stops; rows with icons (explore, airway) at their beats; a source line."""
    _ka_texts(scene, c, "subwhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "subwhy", icons=SUBWHY_ICONS)


def check_subbawal(scene, c):
    """Keep away: a grid of tiles (coin, marble, ball, balloon, cap, button) that pop in at their beats, each with a label, and a red X that stamps on it; a source line."""
    _ka_texts(scene, c, "subbawal", ("title", "src"))
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["subbawal.items"])):
        if not isinstance(it, dict) or it.get("icon") not in SUBBAWAL_ICONS:
            c.error(f"items[{i}]", f"must be an object with an icon from {', '.join(SUBBAWAL_ICONS)}")
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["subbawal.text"])


def check_subrules(scene, c):
    """House rules: rows with a drawn icon (label, sibling, sofa, magnet) and a mark (tone no: red X, ok: teal check) that stamps after the row lands; a source line."""
    _ka_texts(scene, c, "subrules", ("title", "src"))
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["subrules.items"])):
        if not isinstance(it, dict) or it.get("icon") not in SUBRULES_ICONS or it.get("tone") not in ("no", "ok"):
            c.error(f"items[{i}]", f"must be an object with an icon from {', '.join(SUBRULES_ICONS)} and a tone of no or ok")
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["subrules.text"])


def check_subbatt(scene, c):
    """Button batteries: a silver coin battery beside a clock whose hand sweeps round, with a clock pill; a strip of devices (remote, key, thermo, card, toy) with labels that pop in from devAt; a tape pill at tapeAt; a source line."""
    _ka_texts(scene, c, "subbatt", ("title", "clock", "tape", "src"))
    for i, it in enumerate(c.entries(scene, "devices", "", LIMITS["subbatt.devices"])):
        if not isinstance(it, dict) or it.get("icon") not in SUBBATT_ICONS:
            c.error(f"devices[{i}]", f"must be an object with an icon from {', '.join(SUBBATT_ICONS)}")
            continue
        c.text(it, "text", f"devices[{i}].", LIMITS["subbatt.text"])


def check_subtier(scene, c):
    """Red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little coin battery; rows with a round icon badge (batt, air, blue, mute) that bobs; a tip pill at tipAt; a source line under the title."""
    _ka_texts(scene, c, "subtier", ("title", "tip", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["subtier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["subtier.label"])
        if g.get("tone") not in ("er", "now", "talk"):
            c.error(f"groups[{i}].tone", "must be er, now or talk")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["subtier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in SUBTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(SUBTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["subtier.text"])


def check_subrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a toy-block badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "subrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["subrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["subrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["subrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_subcard(scene, c):
    """The closing teal card; under it a play corner: mom (a woman) and dad (a man) sit on a mat beside the whole baby girl (bow) lying smiling, under a high shelf with a lidded toy box; hearts float up."""
    c.text(scene, "tag", "", LIMITS["subcard.tag"])
    _items(scene, c, "lines", LIMITS["subcard.lines"], LIMITS["subcard.line"], "*amber* markup")


# ---------- Dad Lesson #52 (ep252, gagging vs choking / naduduwal o nabubulunan): blnq, blnpov, blnvs, blnwhy, blnseat, blncut, blnready, blntier, blnrefs, blncard ----------
BLNVS_ICONS = ("gag", "choke")
BLNWHY_ICONS = ("guard", "slow", "smooth")
BLNSEAT_ICONS = ("chair", "watch", "car", "walk")
BLNCUT_ICONS = ("nut", "carrot", "apple", "popcorn")
BLNREADY_ICONS = ("class", "ask")
BLNTIER_ICONS = ("air", "mute", "blue", "limp")


def check_blnq(scene, c):
    """Question hook: a tag, a big coral line, a line under it; the whole baby girl (bow) in a high chair gagging on her first spoonful (eyes squeezed, tongue forward, a tear) with loud sound arcs, a bowl and a "?" bubble; a chip at chipAt."""
    _ka_texts(scene, c, "blnq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["blnq.big"])
    c.text(scene, "ask", "", LIMITS["blnq.ask"])


def check_blnpov(scene, c):
    """The dad moment: a handaan under banderitas; the dad (man) holds a small spoon under a bobbing thought bubble; Kyra (bow) lies smiling in her pram, face clear; a name tag; a chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["blnpov.name"])
    _ka_texts(scene, c, "blnpov", ("chip", "stop"))


def check_blnvs(scene, c):
    """Gag vs choke: two cards flip in at their beats, each with a band label (gag teal, choke red), the baby girl's face (gag: loud, with pulsing sound arcs; choke: quiet, bluish lips, a mute sign) and short lines at their beats; a tip pill at tipAt; a source line."""
    _ka_texts(scene, c, "blnvs", ("title", "tip", "src"))
    for i, it in enumerate(c.entries(scene, "slots", "", LIMITS["blnvs.slots"])):
        if not isinstance(it, dict) or it.get("icon") not in BLNVS_ICONS:
            c.error(f"slots[{i}]", f"must be an object with an icon from {', '.join(BLNVS_ICONS)}")
            continue
        c.text(it, "label", f"slots[{i}].", LIMITS["blnvs.label"])
        for j, ln in enumerate(c.entries(it, "lines", f"slots[{i}].", LIMITS["blnvs.lines"])):
            if not isinstance(ln, dict):
                c.error(f"slots[{i}].lines[{j}]", 'must be an object like {"text": "Maingay", "at": "c1"}')
                continue
            c.text(ln, "text", f"slots[{i}].lines[{j}].", LIMITS["blnvs.line"])


def check_blnwhy(scene, c):
    """Why gagging helps: a round inset of the baby girl's (bow) smiling face beside a teal shield where a food blob bounces back; rows with icons (guard, slow, smooth) at their beats; a source line."""
    _ka_texts(scene, c, "blnwhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "blnwhy", icons=BLNWHY_ICONS)


def check_blnseat(scene, c):
    """How to feed safely: rows with a drawn icon (chair, watch, car, walk) and a mark (tone no: red X, ok: teal check) that stamps after the row lands; a source line."""
    _ka_texts(scene, c, "blnseat", ("title", "src"))
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["blnseat.items"])):
        if not isinstance(it, dict) or it.get("icon") not in BLNSEAT_ICONS or it.get("tone") not in ("no", "ok"):
            c.error(f"items[{i}]", f"must be an object with an icon from {', '.join(BLNSEAT_ICONS)} and a tone of no or ok")
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["blnseat.text"])


def check_blncut(scene, c):
    """Cut and avoid: a grape that a knife splits into four quarters beside a quartered cherry tomato; the cut pill at cutAt; an avoid strip of crossed-out foods (nut, carrot, apple, popcorn) with labels at avoidAt; an avoid pill; a source line."""
    _ka_texts(scene, c, "blncut", ("title", "cut", "avoidText", "src"))
    for i, it in enumerate(c.entries(scene, "avoid", "", LIMITS["blncut.avoid"])):
        if not isinstance(it, dict) or it.get("icon") not in BLNCUT_ICONS:
            c.error(f"avoid[{i}]", f"must be an object with an icon from {', '.join(BLNCUT_ICONS)}")
            continue
        c.text(it, "text", f"avoid[{i}].", LIMITS["blncut.text"])


def check_blnready(scene, c):
    """Be ready: a first-aid kit whose lid pops up beside a class certificate; rows with icons (class, ask) at their beats; a source line."""
    _ka_texts(scene, c, "blnready", ("title", "src"))
    _tq_rows(scene, c, "rows", "blnready", icons=BLNREADY_ICONS)


def check_blntier(scene, c):
    """Red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little spoon; rows with a round icon badge (air, mute, blue, limp) that bobs; a source line under the title."""
    _ka_texts(scene, c, "blntier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["blntier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["blntier.label"])
        if g.get("tone") not in ("er", "now", "talk"):
            c.error(f"groups[{i}].tone", "must be er, now or talk")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["blntier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in BLNTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(BLNTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["blntier.text"])


def check_blnrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a spoon badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "blnrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["blnrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["blnrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["blnrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_blncard(scene, c):
    """The closing teal card; under it a room: mom (a woman) and dad (a man) beside the bassinet where the whole baby girl (bow) lies smiling, under a shelf with a bowl, a spoon and a little first-aid kit; hearts float up."""
    c.text(scene, "tag", "", LIMITS["blncard.tag"])
    _items(scene, c, "lines", LIMITS["blncard.lines"], LIMITS["blncard.line"], "*amber* markup")


# ---------- Dad Lesson #50 (ep250, brushing baby's first teeth / unang ngipin): ngpq, ngppov, ngpgum, ngpstart, ngpsmear, ngpday, ngpbote, ngptier, ngprefs, ngpcard ----------
NGPGUM_ICONS = ("cloth", "sun", "moon")
NGPSTART_ICONS = ("tooth", "brush", "handle")
NGPDAY_ICONS = ("sun", "moon")
NGPBOTE_ICONS = ("bed", "sweet", "dentist")
NGPTIER_ICONS = ("white", "brown", "ask")


def check_ngpq(scene, c):
    """Question hook: a tag, a big coral line, a line under it; the whole baby girl (bow) smiling with one little bottom tooth that sparkles, a baby toothbrush and a toothpaste tube with a "?" bob beside her; a chip at chipAt."""
    _ka_texts(scene, c, "ngpq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["ngpq.big"])
    c.text(scene, "ask", "", LIMITS["ngpq.ask"])


def check_ngppov(scene, c):
    """The dad moment: a grocery aisle; the dad (man) holds a baby toothbrush under a bobbing thought bubble; Kyra (bow, no teeth yet) lies smiling in her pram, face clear; a name tag; a chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["ngppov.name"])
    _ka_texts(scene, c, "ngppov", ("chip", "stop"))


def check_ngpgum(scene, c):
    """Before teeth: a round inset of the baby girl's (bow) gummy smile beside a folded soft cloth with water drops that wipes side to side; rows with icons (cloth, sun, moon) at their beats; a source line."""
    _ka_texts(scene, c, "ngpgum", ("title", "src"))
    _tq_rows(scene, c, "rows", "ngpgum", icons=NGPGUM_ICONS)


def check_ngpstart(scene, c):
    """First tooth, start brushing: a pink gum where a little tooth rises up and sparkles, beside a big baby toothbrush (soft bristles, small head, thick handle); rows with icons (tooth, brush, handle) at their beats; a source line."""
    _ka_texts(scene, c, "ngpstart", ("title", "src"))
    _tq_rows(scene, c, "rows", "ngpstart", icons=NGPSTART_ICONS)


def check_ngpsmear(scene, c):
    """Toothpaste: an ask pill at askAt; a toothbrush head with a tiny smear and a magnifier that shows the smear next to one grain of rice; a size pill at sizeAt; an age pill at ageAt; a source line."""
    _ka_texts(scene, c, "ngpsmear", ("title", "ask", "age", "src"))
    c.text(scene, "size", "", LIMITS["ngpsmear.size"])


def check_ngpday(scene, c):
    """Twice a day: one or two time cards (sun, moon) flip in at their beats; under them the whole baby girl (bow) lies on a mat smiling while a small toothbrush wiggles beside her cheek; a tip pill at tipAt; a source line."""
    _ka_texts(scene, c, "ngpday", ("title", "tip", "src"))
    for i, it in enumerate(c.entries(scene, "slots", "", LIMITS["ngpday.slots"])):
        if not isinstance(it, dict) or it.get("icon") not in NGPDAY_ICONS:
            c.error(f"slots[{i}]", f"must be an object with an icon from {', '.join(NGPDAY_ICONS)}")
            continue
        c.text(it, "text", f"slots[{i}].", LIMITS["ngpday.text"])


def check_ngpbote(scene, c):
    """Protect her teeth: rows with a drawn icon (bed: a bottle on a pillow; sweet: a bottle with a candy; dentist: a tooth on a calendar) and a mark (tone no: red X, ok: teal check) that stamps after the row lands; a source line."""
    _ka_texts(scene, c, "ngpbote", ("title", "src"))
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["ngpbote.items"])):
        if not isinstance(it, dict) or it.get("icon") not in NGPBOTE_ICONS or it.get("tone") not in ("no", "ok"):
            c.error(f"items[{i}]", f"must be an object with an icon from {', '.join(NGPBOTE_ICONS)} and a tone of no or ok")
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["ngpbote.text"])


def check_ngptier(scene, c):
    """Red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little tooth; rows with a round icon badge (white, brown, ask) that bobs; a source line under the title."""
    _ka_texts(scene, c, "ngptier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["ngptier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["ngptier.label"])
        if g.get("tone") not in ("er", "now", "talk"):
            c.error(f"groups[{i}].tone", "must be er, now or talk")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["ngptier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in NGPTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(NGPTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["ngptier.text"])


def check_ngprefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a tooth badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "ngprefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["ngprefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["ngprefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["ngprefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_ngpcard(scene, c):
    """The closing teal card; under it a bathroom: mom (a woman) and dad (a man) beside a little sink with a cup of toothbrushes; the whole baby girl (bow) smiles with her one tooth in a bassinet between them; hearts float up."""
    c.text(scene, "tag", "", LIMITS["ngpcard.tag"])
    _items(scene, c, "lines", LIMITS["ngpcard.lines"], LIMITS["ngpcard.line"], "*amber* markup")


# ---------- Dad Lesson #49 (ep249, asleep in a duyan, swing or car seat): duaq, duapov, duawhy, duaflat, duanot, duamove, duatier, duarefs, duacard ----------
DUAWHY_ICONS = ("slump", "chin", "neck")
DUAFLAT_ICONS = ("flat", "duyan", "tilt")
DUANOT_ICONS = ("swing", "bouncer", "carseat", "sling")
DUAMOVE_ICONS = ("car", "crib", "swing", "sling")
DUATIER_ICONS = ("breath", "lips", "wake", "ask")


def check_duaq(scene, c):
    """Question hook: a tag, a big coral line, a line under it; a cloth duyan swings from a ceiling spring with the whole baby girl (bow) asleep in it, z's float up; an infant car seat with her sleeping on the floor; a chip at chipAt."""
    _ka_texts(scene, c, "duaq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["duaq.big"])
    c.text(scene, "ask", "", LIMITS["duaq.ask"])


def check_duapov(scene, c):
    """The dad moment: a living room; Lola (a woman, grey bun) points at Kyra (bow) asleep in her car seat on the floor; the worried dad (man) holds the car keys under a thought bubble; a name tag; Lola's chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["duapov.name"])
    _ka_texts(scene, c, "duapov", ("chip", "stop"))


def check_duawhy(scene, c):
    """Why it's risky: a round inset where the baby girl's (bow) head droops forward in a reclined seat, beside a straw that kinks; rows with icons (slump, chin, neck) at their beats; a source line."""
    _ka_texts(scene, c, "duawhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "duawhy", icons=DUAWHY_ICONS)


def check_duaflat(scene, c):
    """The sleep surface: one to three cards (flat gets a teal check; duyan and tilt get a red X) pop in at their beats; a note pill at noteAt; a source line."""
    _ka_texts(scene, c, "duaflat", ("title", "note", "src"))
    for i, it in enumerate(c.entries(scene, "spots", "", LIMITS["duaflat.spots"])):
        if not isinstance(it, dict) or it.get("icon") not in DUAFLAT_ICONS:
            c.error(f"spots[{i}]", f"must be an object with an icon from {', '.join(DUAFLAT_ICONS)}")
            continue
        c.text(it, "text", f"spots[{i}].", LIMITS["duaflat.text"])


def check_duanot(scene, c):
    """Not for sleep: a 2x2 grid of empty gear cards (swing, bouncer, carseat, sling) pop in at their beats, each with a crossed-moon badge; a note pill at noteAt; a source line."""
    _ka_texts(scene, c, "duanot", ("title", "note", "src"))
    for i, it in enumerate(c.entries(scene, "items", "", LIMITS["duanot.items"])):
        if not isinstance(it, dict) or it.get("icon") not in DUANOT_ICONS:
            c.error(f"items[{i}]", f"must be an object with an icon from {', '.join(DUANOT_ICONS)}")
            continue
        c.text(it, "text", f"items[{i}].", LIMITS["duanot.text"])


def check_duamove(scene, c):
    """What to do: an empty car seat on the floor, a dotted path draws over to the crib where the baby girl (bow) sleeps on her back; rows with icons (car, crib, swing, sling) at their beats; a source line."""
    _ka_texts(scene, c, "duamove", ("title", "src"))
    _tq_rows(scene, c, "rows", "duamove", icons=DUAMOVE_ICONS)


def check_duatier(scene, c):
    """Red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little moon; rows with a round icon badge (breath, lips, wake, ask) that bobs; a source line under the title."""
    _ka_texts(scene, c, "duatier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["duatier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["duatier.label"])
        if g.get("tone") not in ("er", "now", "talk"):
            c.error(f"groups[{i}].tone", "must be er, now or talk")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["duatier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in DUATIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(DUATIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["duatier.text"])


def check_duarefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a moon badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "duarefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["duarefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["duarefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["duarefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_duacard(scene, c):
    """The closing teal card; under it a night nursery: mom (a woman) and dad (a man) stand behind the crib where the baby girl (bow) sleeps on her back; hearts float up."""
    c.text(scene, "tag", "", LIMITS["duacard.tag"])
    _items(scene, c, "lines", LIMITS["duacard.lines"], LIMITS["duacard.line"], "*amber* markup")


# ---------- Dad Lesson #47 (ep247, falls from the bed / nahulog sa kama): hlgq, hlgpov, hlgwhy, hlgnever, hlgdo, hlgafter, hlgtier, hlgrefs, hlgcard ----------
HLGWHY_ICONS = ("kick", "roll", "head", "skull")
HLGNEVER_ICONS = ("bed", "sofa", "table")
HLGDO_ICONS = ("floor", "hand", "reach", "bouncer")
HLGAFTER_ICONS = ("phone", "watch", "sleep")
HLGTIER_ICONS = ("faint", "drowsy", "cry", "bump", "vomit")


def check_hlgq(scene, c):
    """POV hook: a tag, a big coral line, a line under it; the whole baby girl (bow) lies on a big bed near its edge, her legs kick and a little arrow wobbles toward the edge; a wipes pack on a far shelf; a chip at chipAt."""
    _ka_texts(scene, c, "hlgq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["hlgq.big"])
    c.text(scene, "ask", "", LIMITS["hlgq.ask"])


def check_hlgpov(scene, c):
    """The dad moment: a bedroom; the whole baby girl (bow) lies on the bed; the dad (man) stands beside it turning toward a shelf with wipes, a thought bubble; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["hlgpov.name"])
    _ka_texts(scene, c, "hlgpov", ("chip", "stop"))


def check_hlgwhy(scene, c):
    """Why it's risky: a round inset with the whole baby girl (bow) on a mattress, her legs kicking, a dotted arrow to the edge; rows with icons (kick, roll, head, skull) at their beats; a source line."""
    _ka_texts(scene, c, "hlgwhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "hlgwhy", icons=HLGWHY_ICONS)


def check_hlgnever(scene, c):
    """Never leave her alone: one to three spot cards (bed, sofa, table) pop in at their beats, each with a little drawing and a red X that stamps; a note pill at noteAt; a source line."""
    _ka_texts(scene, c, "hlgnever", ("title", "note", "src"))
    for i, it in enumerate(c.entries(scene, "spots", "", LIMITS["hlgnever.spots"])):
        if not isinstance(it, dict) or it.get("icon") not in HLGNEVER_ICONS:
            c.error(f"spots[{i}]", f"must be an object with an icon from {', '.join(HLGNEVER_ICONS)}")
            continue
        c.text(it, "text", f"spots[{i}].", LIMITS["hlgnever.text"])


def check_hlgdo(scene, c):
    """What to do: the whole baby girl (bow) on a changing mat on the floor, the dad's hand resting on her tummy, a basket of diapers and wipes beside them; rows with icons (floor, hand, reach, bouncer) slide in at their beats and light the matching part; a source line."""
    _ka_texts(scene, c, "hlgdo", ("title", "src"))
    _tq_rows(scene, c, "rows", "hlgdo", icons=HLGDO_ICONS)


def check_hlgafter(scene, c):
    """If she falls: the baby girl (bow) asleep in her crib, the dad (man) sitting beside it, a 24-hour clock whose hand turns; rows with icons (phone, watch, sleep) at their beats; a source line."""
    _ka_texts(scene, c, "hlgafter", ("title", "src"))
    _tq_rows(scene, c, "rows", "hlgafter", icons=HLGAFTER_ICONS)


def check_hlgtier(scene, c):
    """What to watch: one or two cards with a band (er red, now amber, talk teal) carrying a little pillow; rows with a round icon badge (faint, drowsy, cry, bump, vomit) that bobs; a source line under the title."""
    _ka_texts(scene, c, "hlgtier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["hlgtier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["hlgtier.label"])
        if g.get("tone") not in ("er", "now", "talk"):
            c.error(f"groups[{i}].tone", "must be er, now or talk")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["hlgtier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in HLGTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(HLGTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["hlgtier.text"])


def check_hlgrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a pillow badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "hlgrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["hlgrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["hlgrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["hlgrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_hlgcard(scene, c):
    """The closing teal card; under it mom (a woman) and dad (a man) sit on a play mat on the floor with the baby girl (bow) between them; hearts float up."""
    c.text(scene, "tag", "", LIMITS["hlgcard.tag"])
    _items(scene, c, "lines", LIMITS["hlgcard.lines"], LIMITS["hlgcard.line"], "*amber* markup")


# ---------- Dad Lesson #46 (ep246, car seat rules / kandong sa taxi): kstq, kstpov, kstarms, kstrear, kstfit, kstride, ksttier, kstrefs, kstcard ----------
KSTREAR_ICONS = ("rear", "limit", "back", "airbag")
KSTFIT_ICONS = ("pinch", "clip", "thin", "pad")
KSTRIDE_ICONS = ("nap", "adult", "clock", "crib", "alone")
KSTTIER_ICONS = ("slump", "used", "crash", "preemie")


def check_kstq(scene, c):
    """Question hook: a tag, a big coral word, a line under it; a side-view taxi drives in place (wheels spin, road dashes slide) with a rear-facing infant seat in the back window holding the whole baby girl (bow); a chip at chipAt."""
    _ka_texts(scene, c, "kstq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["kstq.big"])
    c.text(scene, "ask", "", LIMITS["kstq.ask"])


def check_kstpov(scene, c):
    """The dad moment: inside a taxi seen from the side (window, street lights sliding past); the dad (man, worried) in the back seat holds the whole baby girl (bow) on his lap; lola (a woman, gray bun, glasses) beside him points; a name tag; lola's chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["kstpov.name"])
    _ka_texts(scene, c, "kstpov", ("chip", "stop"))


def check_kstarms(scene, c):
    """Why not on a lap: two panels side by side, adult arms holding a baby (an X stamps at noAt) and the baby girl (bow) buckled in a rear-facing seat (a check pops at yesAt); a big stat counts in at statAt with a shield, its note at statNoteAt; a source line."""
    _ka_texts(scene, c, "kstarms", ("title", "statNote", "src"))
    for k in ("no", "yes", "stat"):
        c.text(scene, k, "", LIMITS["kstarms." + k])


def check_kstrear(scene, c):
    """Where and how: a top-down car with the rear-facing seat in the middle of the back row (an arrow shows it faces the back), the front airbag crossed out; rows with icons (rear, limit, back, airbag) at their beats, each lights its spot on the car; a source line."""
    _ka_texts(scene, c, "kstrear", ("title", "src"))
    _tq_rows(scene, c, "rows", "kstrear", icons=KSTREAR_ICONS)


def check_kstfit(scene, c):
    """Fit check: a big close-up of the whole baby girl (bow) buckled in her seat, two fingers pinch at the strap; checklist cards (pinch, clip, thin, pad) tick in at their beats and the matching part of the seat glows; a source line."""
    _ka_texts(scene, c, "kstfit", ("title", "src"))
    _tq_rows(scene, c, "rows", "kstfit", icons=KSTFIT_ICONS)


def check_kstride(scene, c):
    """On the road: a little car drives along a road from the hospital to a house with a crib, the baby girl (bow) asleep in the window; stop cards (nap, adult, clock, crib, alone) pop in at their beats along a dotted timeline; a source line."""
    _ka_texts(scene, c, "kstride", ("title", "src"))
    _tq_rows(scene, c, "rows", "kstride", icons=KSTRIDE_ICONS)


def check_ksttier(scene, c):
    """What to watch: one to three cards with a band (now amber, stop red, talk teal) carrying a little car seat, rows with a round icon badge (slump, used, crash, preemie) that bobs; a source line under the title."""
    _ka_texts(scene, c, "ksttier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["ksttier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["ksttier.label"])
        if g.get("tone") not in ("talk", "now", "stop"):
            c.error(f"groups[{i}].tone", "must be talk, now or stop")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["ksttier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in KSTTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(KSTTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["ksttier.text"])


def check_kstrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a steering-wheel badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "kstrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["kstrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "CDC", "sub": "cdc.gov", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["kstrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["kstrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_kstcard(scene, c):
    """The closing teal card; under it mom (a woman) and dad (a man) walk home from a parked car, the dad carrying the baby girl (bow) in her infant carrier; hearts float up."""
    c.text(scene, "tag", "", LIMITS["kstcard.tag"])
    _items(scene, c, "lines", LIMITS["kstcard.lines"], LIMITS["kstcard.line"], "*amber* markup")


# ---------- Dad Lesson #44 (ep244, diaper rash): dprq, dprpov, dprwhy, dprsteps, dprskip, dprtier, dprrefs, dprcard ----------
DPRWHY_ICONS = ("wet", "rub", "wipe", "soap")
DPRSKIP_ICONS = ("talc", "soap", "cover", "tight")
DPRTIER_ICONS = ("fever", "hurt", "days", "spread", "newborn")


def check_dprq(scene, c):
    """Bold-number hook: a tag, a big number, a line under it; the whole baby girl (bow) lying on a changing mat in her diaper, two pink patches on the diaper glow; a chip at chipAt."""
    _ka_texts(scene, c, "dprq", ("tag", "chip"))
    c.text(scene, "big", "", LIMITS["dprq.big"])
    c.text(scene, "ask", "", LIMITS["dprq.ask"])


def check_dprpov(scene, c):
    """The dad moment at night: a lamp and a moon window; the dad (man, worried) bends over the changing table where the whole baby girl (bow) lies; lola (a woman, gray bun, glasses) shakes a powder bottle that puffs; a name tag; lola's chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["dprpov.name"])
    _ka_texts(scene, c, "dprpov", ("chip", "stop"))


def check_dprwhy(scene, c):
    """Why: a big doodle diaper in the middle; cause tiles (wet, rub, wipe, soap) pop around it at their beats and the diaper's blush deepens with each; a source line."""
    _ka_texts(scene, c, "dprwhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "dprwhy", icons=DPRWHY_ICONS)


def check_dprsteps(scene, c):
    """What to do: a vertical rail that draws itself down through numbered diaper-pin dots; each step card slides in at its beat; beside the top, the whole baby girl (bow) on a towel with a breeze; a source line."""
    _ka_texts(scene, c, "dprsteps", ("title", "src"))
    _tq_rows(scene, c, "rows", "dprsteps")


def check_dprskip(scene, c):
    """What to skip: product cards (talc, soap, cover, tight) in a 2x2 grid; each card drops in at its beat and a red X stamps on it; a note chip at noteAt; a source line."""
    _ka_texts(scene, c, "dprskip", ("title", "note", "src"))
    _tq_rows(scene, c, "rows", "dprskip", icons=DPRSKIP_ICONS)


def check_dprtier(scene, c):
    """When to see the pedia: one to three cards with a band (talk teal, now amber, er red) carrying a little diaper, rows with a round icon badge that bobs (fever, hurt, days, spread, newborn); a source line under the title."""
    _ka_texts(scene, c, "dprtier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["dprtier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["dprtier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["dprtier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in DPRTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(DPRTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["dprtier.text"])


def check_dprrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a folded-diaper badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "dprrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["dprrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["dprrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["dprrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_dprcard(scene, c):
    """The closing teal card; under it mom (a woman) and dad (a man) smile over the whole baby girl (bow) kicking her feet on a changing mat, a fresh diaper on; hearts float up."""
    c.text(scene, "tag", "", LIMITS["dprcard.tag"])
    _items(scene, c, "lines", LIMITS["dprcard.lines"], LIMITS["dprcard.line"], "*amber* markup")


# ---------- Dad Lesson #43 (ep243, starting solids / signs of readiness): sldq, sldpov, sldage, sldsigns, sldvs, sldfirst, sldtier, sldrefs, sldcard ----------
SLDAGE_ICONS = ("bowl", "no", "milk")
SLDFIRST_ICONS = ("spit", "wait", "nopush", "one")
SLDTIER_ICONS = ("breath", "swell", "eczema", "preemie")


def check_sldq(scene, c):
    """Question hook: a tag, the question; the whole baby girl (bow) sits in a high chair staring at a spoon of lugaw that sways in front of her, steam curls from a bowl; a "?" bubble pops at askAt; a chip at chipAt."""
    _ka_texts(scene, c, "sldq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["sldq.ask"])


def check_sldpov(scene, c):
    """The dad moment: a kitchen table; the dad (man, worried) holds the whole baby girl (bow) on his lap, lola (a woman, gray bun, glasses) offers a spoon of lugaw that wags; a name tag; lola's chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["sldpov.name"])
    _ka_texts(scene, c, "sldpov", ("chip", "stop"))


def check_sldage(scene, c):
    """When: a track with three stops (a bottle, a bottle, a bottle and a bowl), a marker that slides along it (from 0.6 s to 3.6 s); rows with an icon (bowl, no, milk) at their beats; a source line."""
    _ka_texts(scene, c, "sldage", ("title", "src"))
    for i, st in enumerate(c.entries(scene, "stops", "", LIMITS["sldage.stops"])):
        if not isinstance(st, dict):
            c.error(f"stops[{i}]", 'must be an object like {"label": "Birth"}')
            continue
        c.text(st, "label", f"stops[{i}].", LIMITS["sldage.label"])
    _tq_rows(scene, c, "rows", "sldage", icons=SLDAGE_ICONS)


def check_sldsigns(scene, c):
    """The signs: three round panels of the whole baby girl (bow): sitting up with her head steady, a hand bringing a toy to her mouth, swallowing with a little heart; each panel pops at its row's beat; a stat chip at statAt; numbered rows at their beats; a source line."""
    _ka_texts(scene, c, "sldsigns", ("title", "stat", "src"))
    _tq_rows(scene, c, "rows", "sldsigns")


def check_sldvs(scene, c):
    """Not a sign vs a sign: two cards (left: the baby girl chewing her fist under a moon; right: the baby girl in a high chair opening her mouth for a spoon), each with a label and rows at their beats; a source line."""
    _ka_texts(scene, c, "sldvs", ("title", "src"))
    for k in ("left", "right"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"label": "SIGN NA", "rows": [{"text": "...", "at": "c1"}]}')
            continue
        c.text(v, "label", f"{k}.", LIMITS["sldvs.label"])
        for i, r in enumerate(c.entries(v, "rows", f"{k}.", LIMITS["sldvs.rows"])):
            if not isinstance(r, dict):
                c.error(f"{k}.rows[{i}]", 'must be an object like {"text": "...", "at": "c1"}')
                continue
            c.text(r, "text", f"{k}.rows[{i}].", LIMITS["sldvs.text"])


def check_sldfirst(scene, c):
    """The first spoonful: the baby girl (bow) in a high chair with a spoon coming in, a dab of puree bounces back out onto her chin (a loop); rows with an icon (spit, wait, nopush, one) at their beats; a source line."""
    _ka_texts(scene, c, "sldfirst", ("title", "src"))
    _tq_rows(scene, c, "rows", "sldfirst", icons=SLDFIRST_ICONS)


def check_sldtier(scene, c):
    """When to see the pedia: one to three cards with a band (talk teal, now amber, er red) carrying a spoon, rows with a square icon tile that bobs (breath, swell, eczema, preemie); a source line under the title."""
    _ka_texts(scene, c, "sldtier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["sldtier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["sldtier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["sldtier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in SLDTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(SLDTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["sldtier.text"])


def check_sldrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a round bowl badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "sldrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["sldrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["sldrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["sldrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_sldcard(scene, c):
    """The closing teal card; under it the family at a table: the baby girl (bow) in her high chair between mom (a woman) and dad (a man), all smiling; hearts float up."""
    c.text(scene, "tag", "", LIMITS["sldcard.tag"])
    _items(scene, c, "lines", LIMITS["sldcard.lines"], LIMITS["sldcard.line"], "*amber* markup")


# ---------- Dad Lesson #41 (ep241, birthmarks / Mongolian spot o pasa): balq, balpov, balname, balvs, balyear, balother, baltier, balrefs, balcard ----------
BALYEAR_ICONS = ("ok", "fade", "record")
BALTIER_ICONS = ("lump", "face", "grow", "doubt")


def check_balq(scene, c):
    """Question hook: a tag, the question; the whole baby girl (bow) awake on her tummy on a play mat, head up, a blue-gray spot on her lower back above the diaper; a magnifying glass sways over the spot; a "?" bubble pops at askAt; a chip at chipAt."""
    _ka_texts(scene, c, "balq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["balq.ask"])


def check_balpov(scene, c):
    """The dad moment: a nursery with a changing table; the dad (man) holds the whole baby girl (bow) over his shoulder, her back and the blue-gray spot showing; lola (a woman, gray bun) points at it; a name tag; lola's chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["balpov.name"])
    _ka_texts(scene, c, "balpov", ("chip", "stop"))


def check_balname(scene, c):
    """Names it: a name banner and an alias line; the whole baby girl (bow) on her tummy with dashed leader lines to a round skin close-up (two skin layers, pigment dots deep down that pulse blue-gray); a stat chip at statAt; up to three lines at their beats; a source line."""
    _ka_texts(scene, c, "balname", ("title", "name", "alias", "stat", "src"))
    _items(scene, c, "lines", LIMITS["balname.lines"], LIMITS["balname.line"], "one short line each")


def check_balvs(scene, c):
    """Birthmark or bruise: two cards (left: a blue-gray patch that stays put under a calendar whose pages flip; right: a bruise that cycles purple, green, yellow), each with a label and rows at their beats; a source line."""
    _ka_texts(scene, c, "balvs", ("title", "src"))
    for k in ("left", "right"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"label": "BALAT", "rows": [{"text": "...", "at": "c1"}]}')
            continue
        c.text(v, "label", f"{k}.", LIMITS["balvs.label"])
        for i, r in enumerate(c.entries(v, "rows", f"{k}.", LIMITS["balvs.rows"])):
            if not isinstance(r, dict):
                c.error(f"{k}.rows[{i}]", 'must be an object like {"text": "...", "at": "c1"}')
                continue
            c.text(r, "text", f"{k}.rows[{i}].", LIMITS["balvs.text"])


def check_balyear(scene, c):
    """What to do: a track with three stops (birth, a few years, teen), a round skin swatch at each whose spot is lighter at each stop, a marker that slides along it (from 0.6 s to 3.6 s); rows with an icon (ok, fade, record) at their beats; a source line."""
    _ka_texts(scene, c, "balyear", ("title", "src"))
    for i, st in enumerate(c.entries(scene, "stops", "", LIMITS["balyear.stops"])):
        if not isinstance(st, dict):
            c.error(f"stops[{i}]", 'must be an object like {"label": "Birth"}')
            continue
        c.text(st, "label", f"stops[{i}].", LIMITS["balyear.label"])
    _tq_rows(scene, c, "rows", "balyear", icons=BALYEAR_ICONS)


def check_balother(scene, c):
    """Another common birthmark: a name banner; the baby girl's (bow) big face with pink patches on her forehead and eyelids that brighten when her face scrunches to cry (a loop), a little neck patch; a stat chip at statAt; rows at their beats; a source line."""
    _ka_texts(scene, c, "balother", ("title", "name", "stat", "src"))
    _tq_rows(scene, c, "rows", "balother")


def check_baltier(scene, c):
    """When to see the pedia: one to three cards with a band (talk teal, now amber, er red) carrying a magnifying glass, rows with a square icon tile that bobs (lump, face, grow, doubt); a source line under the title."""
    _ka_texts(scene, c, "baltier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["baltier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["baltier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["baltier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in BALTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(BALTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["baltier.text"])


def check_balrefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a round skin-swatch badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "balrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["balrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["balrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["balrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_balcard(scene, c):
    """The closing teal card; under it the dad (man) sits with the whole baby girl (bow) on his lap and lola (a woman, gray bun) beside them, both smiling; hearts float up."""
    c.text(scene, "tag", "", LIMITS["balcard.tag"])
    _items(scene, c, "lines", LIMITS["balcard.lines"], LIMITS["balcard.line"], "*amber* markup")


# ---------- Dad Lesson #40 (ep240, cluster feeding / dede nang dede): cluq, clupov, cluwhat, clumilk, clusign, cluhelp, clutier, clurefs, clucard ----------
CLUMILK_ICONS = ("spurt", "signal", "catch", "bottle")
CLUHELP_ICONS = ("water", "diaper", "cheer", "cue")
CLUTIER_ICONS = ("clock", "hungry", "diaper", "scale")


def check_cluq(scene, c):
    """Question hook: a tag, the question; a night wall with a big clock whose minute hand spins (idle) and little milk drops bunched around its evening hours; the whole baby girl (bow) lies on a mat below with her mouth open, rooting; a milk-drop bubble pops at askAt; a chip at chipAt."""
    _ka_texts(scene, c, "cluq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["cluq.ask"])


def check_clupov(scene, c):
    """The dad moment: a night living room (window with the moon, a wall clock); the mom (woman) on a sofa holds the whole baby girl (bow) wrapped in a blanket, the dad (man) stands beside them with a worried sweat drop; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["clupov.name"])
    _ka_texts(scene, c, "clupov", ("chip", "stop"))


def check_cluwhat(scene, c):
    """What cluster feeding is: two 24-hour strips (usual: milk drops spread evenly; cluster: drops bunched in the evening under a moon), each with a label, landing at their beats; up to three lines at their beats; a source line."""
    _ka_texts(scene, c, "cluwhat", ("title", "src"))
    for k in ("usual", "cluster"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"label": "CLUSTER", "at": "c1"}')
            continue
        c.text(v, "label", f"{k}.", LIMITS["cluwhat.label"])
    _items(scene, c, "lines", LIMITS["cluwhat.lines"], LIMITS["cluwhat.line"], "one short line each")


def check_clumilk(scene, c):
    """Why it happens: the whole baby girl (bow) feeding in the mom's (woman) arms, a dotted arrow loops to a milk jar whose level fills up (from 0.8 s); rows with an icon (spurt, signal, catch, bottle) at their beats; a source line."""
    _ka_texts(scene, c, "clumilk", ("title", "src"))
    _tq_rows(scene, c, "rows", "clumilk", icons=CLUMILK_ICONS)


def check_clusign(scene, c):
    """Count the diapers: a clothesline where six little diapers pop onto pegs one by one (from 0.6 s), a day note pill at noteAt; items with a drop badge slide in at their beats; a source line."""
    _ka_texts(scene, c, "clusign", ("title", "note", "src"))
    _items(scene, c, "items", LIMITS["clusign.items"], LIMITS["clusign.item"], "one short line each")


def check_cluhelp(scene, c):
    """What dad can do: the dad (man) walks in with a tray (a glass of water and a plate) toward the mom (woman) on a sofa holding the whole baby girl (bow); rows with an icon (water, diaper, cheer, cue) at their beats; a source line."""
    _ka_texts(scene, c, "cluhelp", ("title", "src"))
    _tq_rows(scene, c, "rows", "cluhelp", icons=CLUHELP_ICONS)


def check_clutier(scene, c):
    """When to talk to the pedia: one to three cards with a band (talk teal, now amber, er red) carrying a milk drop, rows with a square icon tile that bobs (clock, hungry, diaper, scale); a source line under the title."""
    _ka_texts(scene, c, "clutier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["clutier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["clutier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["clutier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in CLUTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(CLUTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["clutier.text"])


def check_clurefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in at their beats with a little milk-bottle badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "clurefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["clurefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "NHS", "sub": "nhs.uk", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["clurefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["clurefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_clucard(scene, c):
    """The closing teal card; under it a night sofa: the mom (woman) holds the whole baby girl (bow) asleep and full, the dad (man) sits beside them with his arm around the mom, a moon in the window; hearts float up."""
    c.text(scene, "tag", "", LIMITS["clucard.tag"])
    _items(scene, c, "lines", LIMITS["clucard.lines"], LIMITS["clucard.line"], "*amber* markup")


# ---------- Dad Lesson #38 (ep238, first smile / unang ngiti): ngitiq, ngitipov, ngititwo, ngitiplay, ngiticheck, ngitikorek, ngititier, ngitirefs, ngiticard ----------
NGITIPLAY_ICONS = ("face", "talk", "turns", "smile")
NGITITIER_ICONS = ("miss", "lost", "worry", "screen")


def check_ngitiq(scene, c):
    """Question hook: a tag, the question; a night nursery, the whole baby girl (bow) asleep on her back in a bassinet with a tiny smile, z's float and a sparkle twinkles (idle); a heart bubble with a "?" pops at askAt; a chip at chipAt."""
    _ka_texts(scene, c, "ngitiq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["ngitiq.ask"])


def check_ngitipov(scene, c):
    """The dad moment: a night room with a lamp and the moon; the dad (man) leans over the bassinet where the whole baby girl (bow) sleep-smiles, his heart thought bubble beats (idle); a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["ngitipov.name"])
    _ka_texts(scene, c, "ngitipov", ("chip", "stop"))


def check_ngititwo(scene, c):
    """Two kinds of smile: a reflex card (night, the baby girl (bow) asleep with a little smile, z's) and a social card (day, the dad (man) face to face with the awake baby girl smiling back, hearts), each with a label and up to three lines at their beats; a source line."""
    _ka_texts(scene, c, "ngititwo", ("title", "src"))
    for k in ("reflex", "social"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"label": "REFLEX", "at": "c1", "lines": [...]}')
            continue
        c.text(v, "label", f"{k}.", LIMITS["ngititwo.label"])
        _items(v, c, "lines", LIMITS["ngititwo.lines"], LIMITS["ngititwo.line"], "one short line each")


def check_ngitiplay(scene, c):
    """How to bring out the smile: the dad (man) holds the baby girl (bow) face to face, music notes float from his mouth and she smiles back (idle); rows with a moving icon (face, talk, turns, smile) at their beats; a source line."""
    _ka_texts(scene, c, "ngitiplay", ("title", "src"))
    _tq_rows(scene, c, "rows", "ngitiplay", icons=NGITIPLAY_ICONS)


def check_ngiticheck(scene, c):
    """The two-month checklist: a clipboard with a little smiling baby badge on the clip; each item's box ticks at its beat; a source line."""
    _ka_texts(scene, c, "ngiticheck", ("title", "src"))
    _items(scene, c, "items", LIMITS["ngiticheck.items"], LIMITS["ngiticheck.item"], "one short line each")


def check_ngitikorek(scene, c):
    """Corrected age for preemies: three calendar tiles, since birth (at its beat), minus weeks early, equals corrected age; each tile has a value and a sub line; a note at noteAt; a source line."""
    _ka_texts(scene, c, "ngitikorek", ("title", "note", "src"))
    for k in ("since", "early", "corrected"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"value": "4 months", "sub": "mula birth", "at": "c1"}')
            continue
        c.text(v, "value", f"{k}.", LIMITS["ngitikorek.value"])
        c.text(v, "sub", f"{k}.", LIMITS["ngitikorek.sub"], required=False)


def check_ngititier(scene, c):
    """When to talk to the pedia: one to three cards with a smile-shaped band (talk teal, now amber, er red) and rows with a round icon badge that wiggles (miss, lost, worry, screen); a stamp at stampAt; a source line."""
    _ka_texts(scene, c, "ngititier", ("title", "stamp", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["ngititier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["ngititier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["ngititier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in NGITITIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(NGITITIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["ngititier.text"])


def check_ngitirefs(scene, c):
    """The sources: a headline, a checked tag, cards that drop in at their beats with a round smiley badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "ngitirefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["ngitirefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["ngitirefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["ngitirefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_ngiticard(scene, c):
    """The closing teal card; under it a sunny room: a dad (man) and a mom (woman) lean in face to face with the baby girl (bow) on a mat, who smiles back; hearts float up."""
    c.text(scene, "tag", "", LIMITS["ngiticard.tag"])
    _items(scene, c, "lines", LIMITS["ngiticard.lines"], LIMITS["ngiticard.line"], "*amber* markup")


# ---------- Dad Lesson #37 (ep237, straining vs constipation / umiiri si baby): iriq, iripov, iriwhy, iritest, iriweek, irihelp, iritier, irirefs, iricard ----------
IRIWHY_ICONS = ("learn", "lie", "red")
IRIWEEK_ICONS = ("new", "breast", "bottle")
IRIHELP_ICONS = ("knees", "press", "stop", "ask")
IRITIER_ICONS = ("hard", "days", "few", "blood", "green")


def check_iriq(scene, c):
    """Bold-claim hook: a tag, the claim as a question; the whole baby girl (bow) lying on a changing mat, red-faced and straining with her legs drawn up, little effort marks pulse (idle); a "?" bubble pops at askAt and turns into a check at chipAt; a chip at chipAt."""
    _ka_texts(scene, c, "iriq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["iriq.ask"])


def check_iripov(scene, c):
    """The dad moment: a nursery by day, a changing table; the dad (man) leans over the whole baby girl (bow) who strains red-faced with her legs up, the red cheeks pulse (idle), a thought bubble over the dad; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["iripov.name"])
    _ka_texts(scene, c, "iripov", ("chip", "stop"))


def check_iriwhy(scene, c):
    """Why babies strain: the whole baby girl (bow) lying on her back with a round inset beside her (a little door that slowly learns to open, idle) linked by a dashed leader line, a gravity arrow with a red X; rows with a moving icon (learn, lie, red) at their beats; a source line."""
    _ka_texts(scene, c, "iriwhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "iriwhy", icons=IRIWHY_ICONS)


def check_iritest(scene, c):
    """The real test: two diaper cards, ok (teal, a soft round swirl, a check) and no (red, little hard pellets that rattle, an X), each with a label and up to three lines at their beats; a source line."""
    _ka_texts(scene, c, "iritest", ("title", "src"))
    for k in ("ok", "no"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"label": "IRI LANG", "at": "c1", "lines": [...]}')
            continue
        c.text(v, "label", f"{k}.", LIMITS["iritest.label"])
        _items(v, c, "lines", LIMITS["iritest.lines"], LIMITS["iritest.line"], "one short line each")


def check_iriweek(scene, c):
    """How often: rows at their beats, each a label pill, a little week strip of seven diaper dots that fill in (new: one a day, breast: spread out, bottle: most days) and a moving icon (new, breast, bottle), and its text; a note at noteAt; a source line."""
    _ka_texts(scene, c, "iriweek", ("title", "note", "src"))
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["iriweek.rows"])):
        if not isinstance(r, dict) or r.get("icon") not in IRIWEEK_ICONS:
            c.error(f"rows[{i}]", f"must be an object with an icon from {', '.join(IRIWEEK_ICONS)}")
            continue
        c.text(r, "label", f"rows[{i}].", LIMITS["iriweek.label"])
        c.text(r, "text", f"rows[{i}].", LIMITS["iriweek.text"])


def check_irihelp(scene, c):
    """How to help: the dad's (man) hands gently fold the whole baby girl's (bow) knees toward her chest on a changing mat, in a slow loop (a little squat); rows with a moving icon (knees, press, stop, ask) at their beats; a source line."""
    _ka_texts(scene, c, "irihelp", ("title", "src"))
    _tq_rows(scene, c, "rows", "irihelp", icons=IRIHELP_ICONS)


def check_iritier(scene, c):
    """When to get help: one to three diaper-shaped tier cards (a scalloped top band: talk teal, now amber, er red) and rows with a round icon badge that wiggles (hard, days, few, blood, green); a source line."""
    _ka_texts(scene, c, "iritier", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["iritier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["iritier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["iritier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in IRITIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(IRITIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["iritier.text"])


def check_irirefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in from the side at their beats with a round safety-pin badge carrying the number; a chip at chipAt."""
    _ka_texts(scene, c, "irirefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["irirefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["irirefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["irirefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_iricard(scene, c):
    """The closing teal card; under it a sunny room: a dad (man) and a mom (woman) beside the changing mat where the baby girl (bow) kicks and giggles; hearts float up."""
    c.text(scene, "tag", "", LIMITS["iricard.tag"])
    _items(scene, c, "lines", LIMITS["iricard.lines"], LIMITS["iricard.line"], "*amber* markup")


# ---------- Dad Lesson #35 (ep235, day-night reversal / baliktad ang tulog): puyatq, puyatpov, puyatwomb, puyatsun, puyatmoon, puyatnap, puyatweeks, puyattier, puyatrefs, puyatcard ----------
PUYATWOMB_ICONS = ("walk", "rest", "clock")
PUYATSUN_ICONS = ("sun", "talk", "noise", "walk")
PUYATMOON_ICONS = ("lamp", "feed", "noplay", "diaper")
PUYATWEEKS_PATTERNS = ("bits", "some", "night")
PUYATTIER_ICONS = ("sleep", "routine", "wake", "worry")


def check_puyatq(scene, c):
    """Question hook: a tag, the question; two panels, ARAW (sun, the baby girl (bow) asleep on her back in a bare crib, z's float) and GABI (moon, twinkling stars, the same baby wide awake); at flipAt a curved arrow draws from day to night for 0.5 s; a chip at chipAt."""
    _ka_texts(scene, c, "puyatq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["puyatq.ask"])


def check_puyatpov(scene, c):
    """The dad moment: a dark room at night, a window with the moon, a wall clock at 2:00 AM; a sleepy dad (man, droopy eyes, head nodding, idle) holds the wide-awake baby girl (bow); a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["puyatpov.name"])
    _ka_texts(scene, c, "puyatpov", ("chip", "stop"))


def check_puyatwomb(scene, c):
    """Why: two panels, a pregnant mom (woman) walking under the sun with a round inset of the curled baby asleep, and the mom resting in an armchair under the moon with the inset baby awake and kicking (idle); rows with a moving icon (walk, rest, clock) at their beats; a source line."""
    _ka_texts(scene, c, "puyatwomb", ("title", "src"))
    _tq_rows(scene, c, "rows", "puyatwomb", icons=PUYATWOMB_ICONS)


def check_puyatsun(scene, c):
    """Daytime: a window whose curtains slide open at openAt (0.6 s) onto a sunny sky, the sun's rays turn (idle), the baby girl (bow) sits on a mat shaking a rattle (idle); rows with a moving icon (sun, talk, noise, walk) at their beats; a source line."""
    _ka_texts(scene, c, "puyatsun", ("title", "src"))
    _tq_rows(scene, c, "rows", "puyatsun", icons=PUYATSUN_ICONS)


def check_puyatmoon(scene, c):
    """Night-time: a dark room, a window with the moon and stars, a lamp whose glow dims at dimAt (0.8 s), the baby girl (bow) asleep on her back in a bare crib, z's float (idle); rows with a moving icon (lamp, feed, noplay, diaper) at their beats; a source line."""
    _ka_texts(scene, c, "puyatmoon", ("title", "src"))
    _tq_rows(scene, c, "rows", "puyatmoon", icons=PUYATMOON_ICONS)


def check_puyatnap(scene, c):
    """Don't keep her awake: a red X card (the baby girl (bow) crying, an overtired meter fills 0.4 s after its beat for 1.2 s) and a teal check card (a mom (woman) on a sofa next to a bassinet where the baby sleeps on her back); a safe-sleep strip at stripAt; a source line."""
    _ka_texts(scene, c, "puyatnap", ("title", "strip", "src"))
    for k in ("no", "ok"):
        v = scene.get(k)
        if not isinstance(v, dict):
            c.error(k, 'must be an object like {"text": "...", "at": "c1"}')
            continue
        c.text(v, "text", f"{k}.", LIMITS["puyatnap.text"])


def check_puyatweeks(scene, c):
    """When it gets better: a 0-6 month track draws from 0.4 s for 1 s; at each mark's beat a pin drops at month m and a row pops in with its label, a 24-hour day/night strip with sleep blocks (bits: scattered, some: longer at night, night: a long night stretch) and its text; a note at noteAt; a source line."""
    _ka_texts(scene, c, "puyatweeks", ("title", "note", "src"))
    for i, m in enumerate(c.entries(scene, "marks", "", LIMITS["puyatweeks.marks"])):
        if not isinstance(m, dict):
            c.error(f"marks[{i}]", 'must be an object like {"m": 3, "label": "~3 mo", "text": "...", "pattern": "some", "at": "c1"}')
            continue
        v = m.get("m")
        if not (isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 6):
            c.error(f"marks[{i}].m", "must be a month from 0 to 6")
        if m.get("pattern") not in PUYATWEEKS_PATTERNS:
            c.error(f"marks[{i}].pattern", f"must be one of {', '.join(PUYATWEEKS_PATTERNS)}")
        c.text(m, "label", f"marks[{i}].", LIMITS["puyatweeks.label"])
        c.text(m, "text", f"marks[{i}].", LIMITS["puyatweeks.text"])


def check_puyattier(scene, c):
    """When to get help: one to three pillow-shaped tier cards (a coloured top band with a moon: talk teal, now amber, er red) and rows with a round icon badge that bobs (sleep, routine, wake, worry); a note at noteAt; a source line."""
    _ka_texts(scene, c, "puyattier", ("title", "note", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["puyattier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["puyattier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["puyattier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in PUYATTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(PUYATTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["puyattier.text"])


def check_puyatrefs(scene, c):
    """The sources: a headline, a checked tag, cards that drop in at their beats with a star badge that twinkles; a chip at chipAt."""
    _ka_texts(scene, c, "puyatrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["puyatrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["puyatrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["puyatrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_puyatcard(scene, c):
    """The closing teal card; under it a calm night bedroom: a dad (man) and a mom (woman) smile beside a bare crib where the baby girl (bow) sleeps on her back, stars twinkle; hearts float up."""
    c.text(scene, "tag", "", LIMITS["puyatcard.tag"])
    _items(scene, c, "lines", LIMITS["puyatcard.lines"], LIMITS["puyatcard.line"], "*amber* markup")


# ---------- Dad Lesson #34 (ep234, separation anxiety / umiiyak 'pag umaalis ka): layoq, layopov, layoage, layowhy, layopeek, layobye, layotier, layorefs, layocard ----------
LAYOWHY_ICONS = ("eye", "door", "heart")
LAYOPEEK_ICONS = ("peek", "voice", "clock")
LAYOBYE_ICONS = ("hug", "wave", "back")
LAYOTIER_ICONS = ("cry", "long", "weeks", "age", "worry")


def check_layoq(scene, c):
    """Bold-claim hook: a tag, the claim; a doorway where a mom (woman) waves bye, the baby girl (bow) sitting on a mat crying (tears drop, idle); at heartAt a dashed line draws between them and a heart pops and pulses; a chip at chipAt."""
    _ka_texts(scene, c, "layoq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["layoq.ask"])


def check_layopov(scene, c):
    """The dad moment: a front door, a dad (man) with a backpack waving (idle), a mom (woman) holding the sleeping baby girl (bow), a wall calendar page "1 MO"; thought dots drop in before chipAt; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["layopov.name"])
    _ka_texts(scene, c, "layopov", ("chip", "stop"))


def check_layoage(scene, c):
    """When: a 0-36 month track with year ticks; a hump curve draws from 0.4 s for 1.4 s; at each mark's beat a pin drops onto the track at month m with its label, and a card with its text pops into a 2x2 grid below; a source line."""
    _ka_texts(scene, c, "layoage", ("title", "src"))
    for i, m in enumerate(c.entries(scene, "marks", "", LIMITS["layoage.marks"])):
        if not isinstance(m, dict):
            c.error(f"marks[{i}]", 'must be an object like {"m": 9, "label": "~9 mo", "text": "...", "at": "c1"}')
            continue
        v = m.get("m")
        if not (isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 36):
            c.error(f"marks[{i}].m", "must be a month from 0 to 36")
        c.text(m, "label", f"marks[{i}].", LIMITS["layoage.label"])
        c.text(m, "text", f"marks[{i}].", LIMITS["layoage.text"])


def check_layowhy(scene, c):
    """Why: a whole sitting baby girl (bow) looking at a half-open door that swings (idle); a dashed thought bubble with a dad's whole face peeking and a bobbing "?"; rows with a moving icon (eye, door, heart) at their beats; a source line."""
    _ka_texts(scene, c, "layowhy", ("title", "src"))
    _tq_rows(scene, c, "rows", "layowhy", icons=LAYOWHY_ICONS)


def check_layopeek(scene, c):
    """Practice: a dad (man) plays peek-a-boo with the baby girl (bow) on a mat, his hands cover his face and open every 1.6 s from 0.6 s (idle) and she giggles; rows with a moving icon (peek, voice, clock: a bar fills short to long once, 0.4 s after its row for 1 s) at their beats; a source line."""
    _ka_texts(scene, c, "layopeek", ("title", "src"))
    _tq_rows(scene, c, "rows", "layopeek", icons=LAYOPEEK_ICONS)


def check_layobye(scene, c):
    """The goodbye: a door and a wall clock; at closeAt the door swings shut and the clock's hand turns until backAt, when the door opens and a heart pops; numbered steps with a moving icon (hug, wave, back) at their beats; a tip at tipAt; a source line."""
    _ka_texts(scene, c, "layobye", ("title", "tip", "src"))
    _tq_rows(scene, c, "steps", "layobye", icons=LAYOBYE_ICONS)


def check_layotier(scene, c):
    """When to get help: one to three door-shaped tier cards (a coloured door panel with a knob on the left: talk teal, now amber, er red) and rows with a round icon badge that swings (cry, long, weeks, age, worry); a note at noteAt; a source line."""
    _ka_texts(scene, c, "layotier", ("title", "note", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["layotier.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "talk", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["layotier.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["layotier.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in LAYOTIER_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(LAYOTIER_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["layotier.text"])


def check_layorefs(scene, c):
    """The sources: a headline, a checked tag, cards that drop in at their beats with a door-hanger number badge that swings; a chip at chipAt."""
    _ka_texts(scene, c, "layorefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["layorefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["layorefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["layorefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_layocard(scene, c):
    """The closing teal card; under it a dad (man) comes back through an open door, arms open, to a mom (woman) holding the baby girl (bow) who reaches for him; hearts float up."""
    c.text(scene, "tag", "", LIMITS["layocard.tag"])
    _items(scene, c, "lines", LIMITS["layocard.lines"], LIMITS["layocard.line"], "*amber* markup")


# ---------- Dad Lesson #29 (ep229, paligo / how often and how to bathe a baby): paligoq, pawisdad, tubweek, toptail, elbowdip, handstay, tubtiers, bubblerefs, towelcard ----------
TOPTAIL_SPOTS = ("face", "neck", "hands", "bottom")
ELBOWDIP_ICONS = ("tap", "elbow", "soap", "towel")
HANDSTAY_ICONS = ("hand", "towel", "door")
TUBTIERS_ICONS = ("rash", "blister", "burn", "palm", "unsure")


def check_paligoq(scene, c):
    """Guess-the-number hook: a tag, the ask, three tub tiles with a count each drop in (0.5, 0.8, 1.1 s) and bob; at okAt the tile at pick glows teal with a check and the others fade grey; a chip at chipAt."""
    _ka_texts(scene, c, "paligoq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["paligoq.ask"])
    tiles = c.entries(scene, "tiles", "", LIMITS["paligoq.tiles"])
    for i, x in enumerate(tiles):
        if not isinstance(x, str) or not x.strip() or len(x) > LIMITS["paligoq.tile"]:
            c.error(f"tiles[{i}]", f"must be a short count like \"3x\" (up to {LIMITS['paligoq.tile']} characters)")
    pk = scene.get("pick", 2)
    if not isinstance(pk, int) or isinstance(pk, bool) or not 0 <= pk < max(1, len(tiles)):
        c.error("pick", "must be the index (0-2) of the right tile")


def check_pawisdad(scene, c):
    """The dad moment: a hot afternoon room with a sun in the window and an electric fan whose blades spin, a dad (man) holding the sweaty baby girl (bow), sweat drops fall; a thought bubble with a little tub at chipAt; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["pawisdad.name"])
    _ka_texts(scene, c, "pawisdad", ("chip", "stop"))


def check_tubweek(scene, c):
    """How often: a seven-day strip where a little tub pops onto every other day (count tubs, 0.35 s apart) from countAt, a big count that ticks up with a label; a note at noteAt; a source line."""
    _ka_texts(scene, c, "tubweek", ("title", "note", "src"))
    c.text(scene, "label", "", LIMITS["tubweek.label"])
    n = scene.get("count", 3)
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 4:
        c.error("count", "must be a whole number from 1 to 4")


def check_toptail(scene, c):
    """Wash days in between: a whole smiling baby girl (bow) lying on a towel, a washcloth that wipes; at each spot's beat a ring pops on her face, neck, hands or bottom with a label outside on a leader line; a note at noteAt; a source line."""
    _ka_texts(scene, c, "toptail", ("title", "note", "src"))
    for i, it in enumerate(c.entries(scene, "spots", "", LIMITS["toptail.spots"])):
        if not isinstance(it, dict) or it.get("spot") not in TOPTAIL_SPOTS:
            c.error(f"spots[{i}]", f"must be an object with a spot from {', '.join(TOPTAIL_SPOTS)}")
            continue
        c.text(it, "label", f"spots[{i}].", LIMITS["toptail.label"])


def check_elbowdip(scene, c):
    """How to: a baby tub under a tap (a blue drop then a red drop fall), an elbow dips into the water and ripples spread, a little warm gauge settles; numbered rows with a moving icon (tap, elbow, soap, towel) at their beats; a source line."""
    _ka_texts(scene, c, "elbowdip", ("title", "src"))
    _tq_rows(scene, c, "rows", "elbowdip", icons=ELBOWDIP_ICONS)


def check_handstay(scene, c):
    """Never leave her: the baby girl (bow) sitting in a tub, a grown-up's hand resting on her back, a towel on a rail within reach, a door with a red X; rows with a moving icon (hand, towel, door) at their beats, red-tinted for "no": true; a source line."""
    _ka_texts(scene, c, "handstay", ("title", "src"))
    _tq_rows(scene, c, "rows", "handstay", icons=HANDSTAY_ICONS)


def check_tubtiers(scene, c):
    """When to get help: a tile-blue board with one to three tier cards with a coloured left band (talk teal, now amber, er red) and rows with a round bobbing icon badge (rash, blister, burn, palm, unsure); a source line."""
    _ka_texts(scene, c, "tubtiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["tubtiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["tubtiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["tubtiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in TUBTIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(TUBTIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["tubtiers.text"])


def check_bubblerefs(scene, c):
    """The sources: a headline, a checked tag, cards that float up at their beats with a soap-bubble number badge that wobbles; a chip at chipAt."""
    _ka_texts(scene, c, "bubblerefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["bubblerefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["bubblerefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["bubblerefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_towelcard(scene, c):
    """The closing teal card; under it a dad (man) holds the baby girl (bow) wrapped in a hooded towel, she sways, bubbles and hearts float up."""
    c.text(scene, "tag", "", LIMITS["towelcard.tag"])
    _items(scene, c, "lines", LIMITS["towelcard.lines"], LIMITS["towelcard.line"], "*amber* markup")


# ---------- Dad Lesson #28 (ep228, tsupon / pacifier rules): tsupq, tsupcry, tsupwhen, tsupnap, tsupfeed, honeyx, tsupsafe, tsuptiers, tsuprefs, tsupcard ----------
TSUPWHEN_ICONS = ("breast", "bottle")
TSUPNAP_ICONS = ("moon", "drop", "nope")
TSUPSAFE_ICONS = ("cord", "nipple", "crack", "boil")
TSUPTIERS_ICONS = ("ask", "suck", "floppy", "breath")


def check_tsupq(scene, c):
    """Number hook: a tag, the ask, three numbered cards with a pacifier each drop in (0.5, 0.8, 1.1 s) and wobble; a chip at chipAt."""
    _ka_texts(scene, c, "tsupq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["tsupq.ask"])


def check_tsupcry(scene, c):
    """The dad moment: a night living room, a side table with a pacifier and a honey jar, a dad (man) rocking the crying baby girl (bow), tears drop; a thought bubble with a honey jar and his chip at chipAt; a name tag; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["tsupcry.name"])
    _ka_texts(scene, c, "tsupcry", ("chip", "stop"))


def check_tsupwhen(scene, c):
    """When to start: one or two cards slide in at their beats with an icon (breast: a mom (woman) cradling the baby girl; bottle: a milk bottle) and a text; a four-week track fills at fillAt; a note at noteAt; a source line."""
    _ka_texts(scene, c, "tsupwhen", ("title", "note", "src"))
    _tq_rows(scene, c, "cards", "tsupwhen", icons=TSUPWHEN_ICONS)


def check_tsupnap(scene, c):
    """Nap and bedtime: a night crib, the baby girl (bow) asleep with a pacifier, z's float; at dropAt the pacifier slips out and an "ok lang" tag pops; rows with a moving icon (moon, drop, nope) at their beats; a source line."""
    _ka_texts(scene, c, "tsupnap", ("title", "src"))
    _tq_rows(scene, c, "rows", "tsupnap", icons=TSUPNAP_ICONS)


def check_tsupfeed(scene, c):
    """Not instead of a feed: a hungry baby girl (bow) between a draining milk bottle (teal) and a crossed pacifier (red); rows with a check (or a red X for "no": true) at their beats; a source line."""
    _ka_texts(scene, c, "tsupfeed", ("title", "src"))
    _tq_rows(scene, c, "rows", "tsupfeed")


def check_honeyx(scene, c):
    """No honey: a dripping honey jar and a pacifier dipping toward it; at xAt a red X draws across both and a round stamp slams; a stat chip at statAt; a note at noteAt; a source line."""
    _ka_texts(scene, c, "honeyx", ("title", "stamp", "note", "src"))
    c.text(scene, "stat", "", LIMITS["honeyx.stat"])


def check_tsupsafe(scene, c):
    """Safety: a pot with a pacifier bobbing in boiling water, bubbles float; rows with a moving icon (cord, nipple, crack, boil) at their beats, red-tinted for "no": true; a source line."""
    _ka_texts(scene, c, "tsupsafe", ("title", "src"))
    _tq_rows(scene, c, "rows", "tsupsafe", icons=TSUPSAFE_ICONS)


def check_tsuptiers(scene, c):
    """When to get help: an amber board with one to three tier cards with a coloured top band (talk teal, now amber, er red) and rows with a round pulsing icon badge (ask, suck, floppy, breath); a source line."""
    _ka_texts(scene, c, "tsuptiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["tsuptiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["tsuptiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["tsuptiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in TSUPTIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(TSUPTIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["tsuptiers.text"])


def check_tsuprefs(scene, c):
    """The sources: a headline, a checked tag, cards that slide in from the right with a pacifier-shield number badge; a chip at chipAt."""
    _ka_texts(scene, c, "tsuprefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["tsuprefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["tsuprefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["tsuprefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_tsupcard(scene, c):
    """The closing teal card; under it a dad (man) rocks the baby girl (bow) asleep with her pacifier, hearts float up."""
    c.text(scene, "tag", "", LIMITS["tsupcard.tag"])
    _items(scene, c, "lines", LIMITS["tsupcard.lines"], LIMITS["tsupcard.line"], "*amber* markup")


# ---------- Dad Lesson #26 (ep226, padapa o tihaya / safe sleep position): tihayaq, cribnight, posecards, pipeslide, barecrib, roomnear, rollboth, sleeptiers, moonrefs, tihayacard ----------
POSECARDS_POSES = ("back", "side", "tummy")
ROOMNEAR_ICONS = ("crib", "cal", "sofa")
SLEEPTIERS_ICONS = ("ask", "breath", "lips", "wake")


def check_tihayaq(scene, c):
    """Bold-claim hook: a tag, the claim, three little sleeping baby girls (bow) in a row (on her tummy, on her side, on her back); at okAt the first two fade grey with a small X and the back one gets a glowing teal check; a chip at chipAt."""
    _ka_texts(scene, c, "tihayaq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["tihayaq.ask"])


def check_cribnight(scene, c):
    """The dad moment: a night nursery (window, moon), the baby girl (bow) asleep on her back in a crib breathing gently, a dad (man) leaning over the rail; a thought bubble with a milk drop at chipAt; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["cribnight.name"])
    _ka_texts(scene, c, "cribnight", ("chip", "stop"))


def check_posecards(scene, c):
    """Positions: two or three cards slide in at their beats, each a little mattress with a whole sleeping baby girl (bow) on her back, side or tummy and a text; an `"ok": true` card gets a teal check, the others a red X; a note at noteAt; a source line."""
    _ka_texts(scene, c, "posecards", ("title", "note", "src"))
    for i, it in enumerate(c.entries(scene, "cards", "", LIMITS["posecards.cards"])):
        if not isinstance(it, dict) or it.get("pose") not in POSECARDS_POSES:
            c.error(f"cards[{i}]", f"must be an object with a pose from {', '.join(POSECARDS_POSES)}")
            continue
        c.text(it, "text", f"cards[{i}].", LIMITS["posecards.text"])


def check_pipeslide(scene, c):
    """Spit-up: a name banner at nameAt; a whole baby girl (bow) asleep on her back with a little milk drop by her mouth, dashed lines to a round inset: two straws, the air straw on top, a milk drop slides into the lower straw (a loop); labels outside with leader lines; a stat chip at statAt; a note at noteAt; a source line."""
    _ka_texts(scene, c, "pipeslide", ("title", "stat", "note", "src"))
    c.text(scene, "name", "", LIMITS["pipeslide.name"])


def check_barecrib(scene, c):
    """The crib: a crib with a fitted sheet and the baby girl (bow) asleep on her back; a pillow, a blanket, a teddy, a bumper and a side pillow fly out with a red X at outAt; rule rows at their beats (a check, or a red X for "no": true); a source line."""
    _ka_texts(scene, c, "barecrib", ("title", "src"))
    _tq_rows(scene, c, "rules", "barecrib")


def check_roomnear(scene, c):
    """Where: a bedroom, the parents' bed and the baby's crib right beside it, a heart pulses between them; rows with a moving icon (crib rocks, calendar flips, a crossed sofa) at their beats; a source line."""
    _ka_texts(scene, c, "roomnear", ("title", "src"))
    _tq_rows(scene, c, "rows", "roomnear", icons=ROOMNEAR_ICONS)


def check_rollboth(scene, c):
    """Rolling: a whole baby girl (bow) on a mat rolls from her back to her tummy and back (a loop) between two curved arrows; numbered step rows at their beats; a source line."""
    _ka_texts(scene, c, "rollboth", ("title", "src"))
    _tq_rows(scene, c, "steps", "rollboth")


def check_sleeptiers(scene, c):
    """When to get help: a night-blue board with one to three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line."""
    _ka_texts(scene, c, "sleeptiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["sleeptiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "er", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["sleeptiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["sleeptiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in SLEEPTIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(SLEEPTIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["sleeptiers.text"])


def check_moonrefs(scene, c):
    """The sources: a headline, a checked tag, cards with a crescent-moon number badge that rise in at their beats; a chip at chipAt."""
    _ka_texts(scene, c, "moonrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["moonrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["moonrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["moonrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_tihayacard(scene, c):
    """The closing teal card; under it the baby girl (bow) sleeps on her back in a bare crib while a dad (man) watches over the rail and little hearts float up."""
    c.text(scene, "tag", "", LIMITS["tihayacard.tag"])
    _items(scene, c, "lines", LIMITS["tihayacard.lines"], LIMITS["tihayacard.line"], "*amber* markup")


# ---------- Dad Lesson #25 (ep225, kuko ni baby / trimming baby's nails): kukoq, kukonap, wavehand, trimtools, naptrim, tippress, nailcal, nailtiers, clipperrefs, kukocard ----------
TRIMTOOLS_ICONS = ("file", "clip", "snip")
NAPTRIM_ICONS = ("moon", "bath")
NAILCAL_ICONS = ("hand", "foot")
NAILTIERS_ICONS = ("red", "hard", "pus", "worry")


def check_kukoq(scene, c):
    """Question hook: a tag, the ask, a smiling baby girl (bow) with a little scratch on her cheek, one tiny hand waving by her face; a chip at chipAt."""
    _ka_texts(scene, c, "kukoq", ("tag", "chip"))
    c.text(scene, "ask", "", LIMITS["kukoq.ask"])


def check_kukonap(scene, c):
    """The dad moment: the baby girl (bow) on a mat waving her hands, a dad (man) kneeling with a tiny baby nail clipper that shakes; a name tag; his chip at chipAt; the stop chip at stopAt."""
    c.text(scene, "name", "", LIMITS["kukonap.name"])
    _ka_texts(scene, c, "kukonap", ("chip", "stop"))


def check_wavehand(scene, c):
    """Why: a name banner at nameAt, a whole smiling baby girl (bow) whose arms wave, a round close-up of her tiny hand with a nail that grows; labels outside with leader lines; a stat chip at statAt; a note at noteAt; a source line."""
    _ka_texts(scene, c, "wavehand", ("title", "stat", "note", "src"))
    c.text(scene, "name", "", LIMITS["wavehand.name"])


def check_trimtools(scene, c):
    """Which tool: tool cards slide in at their beats, each with a moving icon (file sweeps, clipper clicks, scissors snip) and an optional tag; a crossed-out adult clipper card at nopeAt; a source line."""
    _ka_texts(scene, c, "trimtools", ("title", "nope", "src"))
    for i, it in enumerate(c.entries(scene, "tools", "", LIMITS["trimtools.tools"])):
        if not isinstance(it, dict) or it.get("icon") not in TRIMTOOLS_ICONS:
            c.error(f"tools[{i}]", f"must be an object with an icon from {', '.join(TRIMTOOLS_ICONS)}")
            continue
        c.text(it, "text", f"tools[{i}].", LIMITS["trimtools.text"])
        c.text(it, "tag", f"tools[{i}].", LIMITS["trimtools.tag"], required=False)


def check_naptrim(scene, c):
    """When: a night window whose moon glows over a sleeping baby girl (bow) with floating z's; option cards with a moving icon (moon, bath) pop in at their beats; a source line."""
    _ka_texts(scene, c, "naptrim", ("title", "src"))
    _tq_rows(scene, c, "opts", "naptrim", icons=NAPTRIM_ICONS)


def check_tippress(scene, c):
    """How: a round close-up of a tiny fingertip, a thumb presses the skin down and away from the nail while a file sweeps; rule rows at their beats, a check mark draws for a do, a red X for a "no": true row; a source line."""
    _ka_texts(scene, c, "tippress", ("title", "src"))
    _tq_rows(scene, c, "rules", "tippress")


def check_nailcal(scene, c):
    """How often: one or two rows, each a hand or foot icon, a label, a strip of days (week: 7, month: 30 dots) where `count` trim days tick in, and a text; a note at noteAt; a source line."""
    _ka_texts(scene, c, "nailcal", ("title", "note", "src"))
    for i, r in enumerate(c.entries(scene, "rows", "", LIMITS["nailcal.rows"])):
        if not isinstance(r, dict) or r.get("icon") not in NAILCAL_ICONS or r.get("per") not in ("week", "month"):
            c.error(f"rows[{i}]", f"must be an object with an icon from {', '.join(NAILCAL_ICONS)} and per week or month")
            continue
        if not (isinstance(r.get("count"), int) and 1 <= r["count"] <= 3):
            c.error(f"rows[{i}].count", "must be 1, 2 or 3 trim days")
        c.text(r, "label", f"rows[{i}].", LIMITS["nailcal.label"])
        c.text(r, "text", f"rows[{i}].", LIMITS["nailcal.text"])


def check_nailtiers(scene, c):
    """When to get help: a nail-pink board with one to three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line."""
    _ka_texts(scene, c, "nailtiers", ("title", "src"))
    for i, g in enumerate(c.entries(scene, "groups", "", LIMITS["nailtiers.groups"])):
        if not isinstance(g, dict):
            c.error(f"groups[{i}]", 'must be an object like {"label": "...", "tone": "now", "at": "c0", "rows": [...]}')
            continue
        c.text(g, "label", f"groups[{i}].", LIMITS["nailtiers.label"])
        if g.get("tone") not in ("talk", "now", "er"):
            c.error(f"groups[{i}].tone", "must be talk, now or er")
        for j, r in enumerate(c.entries(g, "rows", f"groups[{i}].", LIMITS["nailtiers.rows"])):
            if not isinstance(r, dict) or r.get("icon") not in NAILTIERS_ICONS:
                c.error(f"groups[{i}].rows[{j}]", f"must be an object with an icon from {', '.join(NAILTIERS_ICONS)}")
                continue
            c.text(r, "text", f"groups[{i}].rows[{j}].", LIMITS["nailtiers.text"])


def check_clipperrefs(scene, c):
    """The sources: a headline, a checked tag, cards with a fingernail-shaped number badge that rise in at their beats; a chip at chipAt."""
    _ka_texts(scene, c, "clipperrefs", ("headline", "chip"))
    for i, r in enumerate(c.entries(scene, "refs", "", LIMITS["clipperrefs.refs"])):
        if not isinstance(r, dict):
            c.error(f"refs[{i}]", 'must be an object like {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}')
            continue
        c.text(r, "name", f"refs[{i}].", LIMITS["clipperrefs.name"])
        c.text(r, "sub", f"refs[{i}].", LIMITS["clipperrefs.sub"], required=False)
    if not (isinstance(scene["checked"], str) and re.fullmatch(r"\d{2}/\d{4}", scene["checked"])):
        c.error("checked", 'must be the month the sources were checked, like "12/2026"')


def check_kukocard(scene, c):
    """The closing teal card; under it the baby girl (bow) sleeps on a dad's (man) arm while he files her nails gently and little hearts float up."""
    c.text(scene, "tag", "", LIMITS["kukocard.tag"])
    _items(scene, c, "lines", LIMITS["kukocard.lines"], LIMITS["kukocard.line"], "*amber* markup")


CHECKS = {"app": check_app, "cta": check_cta, "list": check_list, "quote": check_quote, "compare": check_compare, "stat": check_stat,
          "code": check_code, "steps": check_steps, "chart": check_chart, "hook": check_hook, "chat": check_chat,
          "title": check_title, "counter": check_counter, "storybook": check_storybook, "payoff": check_payoff, "outro": check_outro,
          "lockscreen": check_lockscreen, "nightlog": check_nightlog, "toolrun": check_toolrun, "stickies": check_stickies,
          "call": check_call, "voicenote": check_voicenote,
          "fridge": check_fridge, "battery": check_battery, "photochat": check_photochat, "mealboard": check_mealboard,
          "receipt": check_receipt, "budgetbar": check_budgetbar,
          "povcard": check_povcard, "bagspread": check_bagspread, "snapask": check_snapask, "packcheck": check_packcheck,
          "nightmorning": check_nightmorning,
          "seesaw": check_seesaw, "taskpile": check_taskpile, "voicecup": check_voicecup, "dutyboard": check_dutyboard,
          "sendshot": check_sendshot,
          "memjar": check_memjar, "monthcal": check_monthcal, "nightmic": check_nightmic, "letterfold": check_letterfold,
          "onehand": check_onehand, "armmic": check_armmic, "standup3": check_standup3, "callread": check_callread,
          "askcard": check_askcard, "shirtspot": check_shirtspot, "splitflow": check_splitflow, "facegrid": check_facegrid,
          "flagstack": check_flagstack, "refcard": check_refcard, "pediacard": check_pediacard,
          "checkcry": check_checkcry, "duskroom": check_duskroom, "ruleof3": check_ruleof3, "cuebaby": check_cuebaby,
          "monthpath": check_monthpath, "soothekit": check_soothekit, "breakcard": check_breakcard,
          "alertladder": check_alertladder, "shelfrefs": check_shelfrefs, "heartnote": check_heartnote,
          "swirlhook": check_swirlhook, "feedscroll": check_feedscroll, "agegate": check_agegate, "swapcards": check_swapcards,
          "lolacall": check_lolacall, "pinboard": check_pinboard, "stethnote": check_stethnote,
          "hichook": check_hichook, "threadhead": check_threadhead, "normalnote": check_normalnote, "feedpause": check_feedpause,
          "sourcescan": check_sourcescan, "flagsplit": check_flagsplit, "refclip": check_refclip, "armscard": check_armscard,
          "pagestuck": check_pagestuck, "cribside": check_cribside, "explain3": check_explain3, "quizcard": check_quizcard,
          "pathook": check_pathook, "airbelly": check_airbelly, "burphold": check_burphold, "burpclock": check_burpclock,
          "bikelegs": check_bikelegs, "pediaalarm": check_pediaalarm, "tickrefs": check_tickrefs, "wavebye": check_wavebye,
          "aislewin": check_aislewin, "listscraps": check_listscraps, "doormic": check_doormic, "aislesort": check_aislesort,
          "startlepov": check_startlepov, "nightsearch": check_nightsearch, "moroname": check_moroname, "triggertiles": check_triggertiles, "fadecurve": check_fadecurve, "swaddlecheck": check_swaddlecheck, "stoplight": check_stoplight, "stamprefs": check_stamprefs, "nightlight": check_nightlight,
          "shiftq": check_shiftq, "bothup": check_bothup, "couchmic": check_couchmic, "shiftbar": check_shiftbar,
          "phonepeek": check_phonepeek, "qrbeam": check_qrbeam, "approvetap": check_approvetap, "laptopawake": check_laptopawake,
          "packmyth": check_packmyth, "cartnight": check_cartnight, "shotpick": check_shotpick, "unitrank": check_unitrank,
          "nightfeed": check_nightfeed, "watchloop": check_watchloop, "firstping": check_firstping, "okfirst": check_okfirst,
          "lidshut": check_lidshut, "repopick": check_repopick, "strollerwalk": check_strollerwalk, "branchcard": check_branchcard,
          "fridgenote": check_fridgenote, "lolabuzz": check_lolabuzz, "walkmic": check_walkmic, "sitsheet": check_sitsheet,
          "hotdraft": check_hotdraft, "sinkstack": check_sinkstack, "pastecalm": check_pastecalm, "tonedial": check_tonedial,
          "deskpile": check_deskpile, "micplan": check_micplan, "searchtabs": check_searchtabs, "datetrail": check_datetrail, "qflip": check_qflip,
          "whovoice": check_whovoice, "napdesk": check_napdesk, "connplug": check_connplug, "scriptvoice": check_scriptvoice, "hopcut": check_hopcut,
          "minutedial": check_minutedial, "matcry": check_matcry, "musclemap": check_musclemap, "tummyclock": check_tummyclock, "trickgrid": check_trickgrid, "awakerule": check_awakerule, "headcheck": check_headcheck, "matrefs": check_matrefs, "chesthug": check_chesthug,
          "powdermyth": check_powdermyth, "balotbaby": check_balotbaby, "sweatpore": check_sweatpore, "rashmap": check_rashmap, "coolkit": check_coolkit, "skipshelf": check_skipshelf, "rashtiers": check_rashtiers, "sampayrefs": check_sampayrefs, "breezecard": check_breezecard,
          "diaperpeek": check_diaperpeek, "changemat": check_changemat, "daystrip": check_daystrip, "milkpair": check_milkpair, "swatchfan": check_swatchfan, "alarmswatch": check_alarmswatch, "wipesrefs": check_wipesrefs, "cleancard": check_cleancard,
          "vibelist": check_vibelist, "shnscroll": check_shnscroll, "cablelink": check_cablelink, "vibeprompt": check_vibeprompt, "finetags": check_finetags,
          "twominds": check_twominds, "twosetup": check_twosetup, "nightsend": check_nightsend, "assignlist": check_assignlist, "nightcheck": check_nightcheck,
          "mcardq": check_mcardq, "linkonce": check_linkonce, "brewsend": check_brewsend, "optpick": check_optpick, "exportduo": check_exportduo,
          "printpage": check_printpage, "capswitch": check_capswitch, "bookprompt": check_bookprompt, "qaloop": check_qaloop, "pdfdrop": check_pdfdrop,
          "rcptfan": check_rcptfan, "snapstack": check_snapstack, "sheetask": check_sheetask, "cellgrid": check_cellgrid, "weekloop": check_weekloop,
          "billq": check_billq, "billprompt": check_billprompt, "boardbuild": check_boardbuild, "pinhome": check_pinhome, "wgtcatch": check_wgtcatch,
          "learnq": check_learnq, "waveicon": check_waveicon, "tutorsay": check_tutorsay, "hushmode": check_hushmode, "recapflip": check_recapflip,
          "grabhand": check_grabhand, "dayclock": check_dayclock, "lidrule": check_lidrule, "planbadge": check_planbadge, "reviewgate": check_reviewgate,
          "retypestack": check_retypestack, "remembernote": check_remembernote, "nightask": check_nightask, "memtopics": check_memtopics, "memoff": check_memoff,
          "tlclaim": check_tlclaim, "langpick": check_langpick, "kyramic": check_kyramic, "hatilist": check_hatilist, "micwave": check_micwave,
          "tabdoc": check_tabdoc, "gcflood": check_gcflood, "docprompt": check_docprompt, "tabfill": check_tabfill, "linkshare": check_linkshare,
          "qwcold": check_qwcold, "qwswitch": check_qwswitch, "qwkeyhold": check_qwkeyhold, "qwspeak": check_qwspeak, "qwrules": check_qwrules,
          "cpjam": check_cpjam, "cpdash": check_cpdash, "cpask": check_cpask, "cpdoc": check_cpdoc, "cppark": check_cppark,
          "scamq": check_scamq, "shotguard": check_shotguard, "redask": check_redask, "flagpins": check_flagpins, "antiscam": check_antiscam,
          "ctrfirst": check_ctrfirst, "pdfpick": check_pdfpick, "clauseask": check_clauseask, "pagecite": check_pagecite, "askclient": check_askclient,
          "plkq": check_plkq, "plkwave": check_plkwave, "plkplan": check_plkplan, "plkstall": check_plkstall, "plkleft": check_plkleft,
          "kpq": check_kpq, "kpconn": check_kpconn, "kpplug": check_kpplug, "kpslash": check_kpslash, "kpdocx": check_kpdocx,
          "pjq": check_pjq, "pjshelf": check_pjshelf, "pjrules": check_pjrules, "pjnight": check_pjnight, "pjcarry": check_pjcarry,
          "tiraq": check_tiraq, "tirasnap": check_tirasnap, "tiraask": check_tiraask, "tiramenu": check_tiramenu, "tirarules": check_tirarules,
          "phxq": check_phxq, "phxapps": check_phxapps, "phxalarm": check_phxalarm, "phxcards": check_phxcards, "phxtips": check_phxtips,
          "bshq": check_bshq, "bshask": check_bshask, "bshgrid": check_bshgrid, "bshnight": check_bshnight, "bshtips": check_bshtips,
          "wbdq": check_wbdq, "wbdask": check_wbdask, "wbdsort": check_wbdsort, "wbdtime": check_wbdtime, "wbdtips": check_wbdtips,
          "lskq": check_lskq, "lskset": check_lskset, "lsktalk": check_lsktalk, "lskdoc": check_lskdoc, "lsktips": check_lsktips,
          "inbq": check_inbq, "inblink": check_inblink, "inbask": check_inbask, "inbsend": check_inbsend, "inbtips": check_inbtips,
          "acdq": check_acdq, "acdadd": check_acdadd, "acdask": check_acdask, "acdstep": check_acdstep, "acdtips": check_acdtips,
          "ulmq": check_ulmq, "ulmset": check_ulmset, "ulmask": check_ulmask, "ulmtool": check_ulmtool, "ulmtips": check_ulmtips,
          "gcdq": check_gcdq, "gcdlink": check_gcdlink, "gcdask": check_gcdask, "gcdadd": check_gcdadd, "gcdtips": check_gcdtips,
          "askloop": check_askloop, "nlinkset": check_nlinkset, "famprompt": check_famprompt, "pagebuild": check_pagebuild, "shareedit": check_shareedit,
          "soloclick": check_soloclick, "talkwave": check_talkwave, "sheetsnap": check_sheetsnap, "calslide": check_calslide,
          "circlehint": check_circlehint, "holdup": check_holdup, "usagejar": check_usagejar,
          "toothmyth": check_toothmyth, "droolbib": check_droolbib, "toothtime": check_toothtime, "nocause": check_nocause, "gumsigns": check_gumsigns, "coolring": check_coolring, "toothalarm": check_toothalarm, "toothrefs": check_toothrefs, "smilecard": check_smilecard,
          "zerodrop": check_zerodrop, "lolacup": check_lolacup, "milkfill": check_milkfill, "eggtummy": check_eggtummy, "scoopcheck": check_scoopcheck, "sunswitch": check_sunswitch, "cupday": check_cupday, "wetalarm": check_wetalarm, "jugrefs": check_jugrefs, "bottlecard": check_bottlecard,
          "eyeq": check_eyeq, "crossnap": check_crossnap, "eyelearn": check_eyelearn, "foldpeek": check_foldpeek, "whycheck": check_whycheck, "eyealarm": check_eyealarm, "eyerefs": check_eyerefs, "peekcard": check_peekcard,
          "spotq": check_spotq, "chestnap": check_chestnap, "skullmap": check_skullmap, "pulsefeel": check_pulsefeel, "spotclose": check_spotclose, "domealarm": check_domealarm, "bonnetrefs": check_bonnetrefs, "palmcard": check_palmcard,
          "breathq": check_breathq, "cribwatch": check_cribwatch, "pausewave": check_pausewave, "noisecheck": check_noisecheck, "calmcheck": check_calmcheck, "lungalarm": check_lungalarm, "mobilerefs": check_mobilerefs, "breathcard": check_breathcard,
          "flatq": check_flatq, "crownpat": check_crownpat, "platemap": check_platemap, "pillowx": check_pillowx, "turnweek": check_turnweek, "tiltflag": check_tiltflag, "quiltrefs": check_quiltrefs, "cuddlecard": check_cuddlecard,
          "sabinila": check_sabinila, "downup": check_downup, "crymeter": check_crymeter, "bigverdict": check_bigverdict, "cribbreak": check_cribbreak, "crytalk": check_crytalk, "verdictrefs": check_verdictrefs, "lolahug": check_lolahug,
          "ulanq": check_ulanq, "rainpane": check_rainpane, "dropscope": check_dropscope, "splashstamp": check_splashstamp, "sinksuds": check_sinksuds, "umbreltier": check_umbreltier, "puddlerefs": check_puddlerefs, "payongcard": check_payongcard,
          "bumpcount": check_bumpcount, "mirrorpeek": check_mirrorpeek, "twinbumps": check_twinbumps, "bumpclock": check_bumpclock, "dodont": check_dodont, "skinladder": check_skinladder, "soaprefs": check_soaprefs, "kisscard": check_kisscard,
          "flakepov": check_flakepov, "towelhair": check_towelhair, "capnamed": check_capnamed, "softbrush": check_softbrush, "nopickx": check_nopickx, "hairgrow": check_hairgrow, "capflags": check_capflags, "combrefs": check_combrefs, "brushcard": check_brushcard,
          "tintq": check_tintq, "lolawindow": check_lolawindow, "bilidown": check_bilidown, "lightlook": check_lightlook, "sunnope": check_sunnope, "feedclock": check_feedclock, "tintflags": check_tintflags, "lamprefs": check_lamprefs, "glowcard": check_glowcard,
          "dilaq": check_dilaq, "dilapov": check_dilapov, "dilavs": check_dilavs, "dilawipe": check_dilawipe, "dilawhy": check_dilawhy, "dilamom": check_dilamom, "dilatiers": check_dilatiers, "dilarefs": check_dilarefs, "dilacard": check_dilacard,
          "heleq": check_heleq, "helepov": check_helepov, "helenorm": check_helenorm, "helesteps": check_helesteps, "helesame": check_helesame, "heledrowsy": check_heledrowsy, "helesafe": check_helesafe, "heletier": check_heletier, "helerefs": check_helerefs, "helecard": check_helecard,
          "subq": check_subq, "subpov": check_subpov, "subwhy": check_subwhy, "subbawal": check_subbawal, "subrules": check_subrules, "subbatt": check_subbatt, "subtier": check_subtier, "subrefs": check_subrefs, "subcard": check_subcard,
          "blnq": check_blnq, "blnpov": check_blnpov, "blnvs": check_blnvs, "blnwhy": check_blnwhy, "blnseat": check_blnseat, "blncut": check_blncut, "blnready": check_blnready, "blntier": check_blntier, "blnrefs": check_blnrefs, "blncard": check_blncard,
          "ngpq": check_ngpq, "ngppov": check_ngppov, "ngpgum": check_ngpgum, "ngpstart": check_ngpstart, "ngpsmear": check_ngpsmear, "ngpday": check_ngpday, "ngpbote": check_ngpbote, "ngptier": check_ngptier, "ngprefs": check_ngprefs, "ngpcard": check_ngpcard,
          "duaq": check_duaq, "duapov": check_duapov, "duawhy": check_duawhy, "duaflat": check_duaflat, "duanot": check_duanot, "duamove": check_duamove, "duatier": check_duatier, "duarefs": check_duarefs, "duacard": check_duacard,
          "hlgq": check_hlgq, "hlgpov": check_hlgpov, "hlgwhy": check_hlgwhy, "hlgnever": check_hlgnever, "hlgdo": check_hlgdo, "hlgafter": check_hlgafter, "hlgtier": check_hlgtier, "hlgrefs": check_hlgrefs, "hlgcard": check_hlgcard,
          "kstq": check_kstq, "kstpov": check_kstpov, "kstarms": check_kstarms, "kstrear": check_kstrear, "kstfit": check_kstfit, "kstride": check_kstride, "ksttier": check_ksttier, "kstrefs": check_kstrefs, "kstcard": check_kstcard,
          "dprq": check_dprq, "dprpov": check_dprpov, "dprwhy": check_dprwhy, "dprsteps": check_dprsteps, "dprskip": check_dprskip, "dprtier": check_dprtier, "dprrefs": check_dprrefs, "dprcard": check_dprcard,
          "sldq": check_sldq, "sldpov": check_sldpov, "sldage": check_sldage, "sldsigns": check_sldsigns, "sldvs": check_sldvs, "sldfirst": check_sldfirst, "sldtier": check_sldtier, "sldrefs": check_sldrefs, "sldcard": check_sldcard,
          "balq": check_balq, "balpov": check_balpov, "balname": check_balname, "balvs": check_balvs, "balyear": check_balyear, "balother": check_balother, "baltier": check_baltier, "balrefs": check_balrefs, "balcard": check_balcard,
          "cluq": check_cluq, "clupov": check_clupov, "cluwhat": check_cluwhat, "clumilk": check_clumilk, "clusign": check_clusign, "cluhelp": check_cluhelp, "clutier": check_clutier, "clurefs": check_clurefs, "clucard": check_clucard,
          "ngitiq": check_ngitiq, "ngitipov": check_ngitipov, "ngititwo": check_ngititwo, "ngitiplay": check_ngitiplay, "ngiticheck": check_ngiticheck, "ngitikorek": check_ngitikorek, "ngititier": check_ngititier, "ngitirefs": check_ngitirefs, "ngiticard": check_ngiticard,
          "iriq": check_iriq, "iripov": check_iripov, "iriwhy": check_iriwhy, "iritest": check_iritest, "iriweek": check_iriweek, "irihelp": check_irihelp, "iritier": check_iritier, "irirefs": check_irirefs, "iricard": check_iricard,
          "puyatq": check_puyatq, "puyatpov": check_puyatpov, "puyatwomb": check_puyatwomb, "puyatsun": check_puyatsun, "puyatmoon": check_puyatmoon, "puyatnap": check_puyatnap, "puyatweeks": check_puyatweeks, "puyattier": check_puyattier, "puyatrefs": check_puyatrefs, "puyatcard": check_puyatcard,
          "layoq": check_layoq, "layopov": check_layopov, "layoage": check_layoage, "layowhy": check_layowhy, "layopeek": check_layopeek, "layobye": check_layobye, "layotier": check_layotier, "layorefs": check_layorefs, "layocard": check_layocard,
          "sapatq": check_sapatq, "sapatpov": check_sapatpov, "sapatcue": check_sapatcue, "sapatfeed": check_sapatfeed, "sapatdiaper": check_sapatdiaper, "sapatweigh": check_sapatweigh, "sapattiers": check_sapattiers, "sapatrefs": check_sapatrefs, "sapatcard": check_sapatcard,
          "paligoq": check_paligoq, "pawisdad": check_pawisdad, "tubweek": check_tubweek, "toptail": check_toptail, "elbowdip": check_elbowdip, "handstay": check_handstay, "tubtiers": check_tubtiers, "bubblerefs": check_bubblerefs, "towelcard": check_towelcard,
          "tsupq": check_tsupq, "tsupcry": check_tsupcry, "tsupwhen": check_tsupwhen, "tsupnap": check_tsupnap, "tsupfeed": check_tsupfeed, "honeyx": check_honeyx, "tsupsafe": check_tsupsafe, "tsuptiers": check_tsuptiers, "tsuprefs": check_tsuprefs, "tsupcard": check_tsupcard,
          "tihayaq": check_tihayaq, "cribnight": check_cribnight, "posecards": check_posecards, "pipeslide": check_pipeslide, "barecrib": check_barecrib, "roomnear": check_roomnear, "rollboth": check_rollboth, "sleeptiers": check_sleeptiers, "moonrefs": check_moonrefs, "tihayacard": check_tihayacard,
          "kukoq": check_kukoq, "kukonap": check_kukonap, "wavehand": check_wavehand, "trimtools": check_trimtools, "naptrim": check_naptrim, "tippress": check_tippress, "nailcal": check_nailcal, "nailtiers": check_nailtiers, "clipperrefs": check_clipperrefs, "kukocard": check_kukocard,
          "tearq": check_tearq, "mutamorn": check_mutamorn, "ductmap": check_ductmap, "cottonsteps": check_cottonsteps, "swabmaybe": check_swabmaybe, "ductyear": check_ductyear, "eyetiers": check_eyetiers, "tissuerefs": check_tissuerefs, "eyecard": check_eyecard,
          "andq": check_andq, "walkwhy": check_walkwhy, "walkcheck": check_walkcheck, "walkhazard": check_walkhazard, "walkstamp": check_walkstamp, "walkswap": check_walkswap, "walktier": check_walktier, "wheelrefs": check_wheelrefs, "walkcard": check_walkcard,
          "tbiq": check_tbiq, "tbiwhy": check_tbiwhy, "tbicheck": check_tbicheck, "tbivs": check_tbivs, "tbistamp": check_tbistamp, "tbido": check_tbido, "tbitier": check_tbitier, "tbirefs": check_tbirefs, "tbicard": check_tbicard,
          "tgtq": check_tgtq, "tgtwhy": check_tgtwhy, "tgtcheck": check_tgtcheck, "tgthours": check_tgthours, "tgtstamp": check_tgtstamp, "tgtdo": check_tgtdo, "tgttier": check_tgttier, "tgtrefs": check_tgtrefs, "tgtcard": check_tgtcard,
          "algq": check_algq, "algwhy": check_algwhy, "algcheck": check_algcheck, "algday": check_algday, "algstamp": check_algstamp, "algdo": check_algdo, "algtier": check_algtier, "algrefs": check_algrefs, "algcard": check_algcard,
          "lmgq": check_lmgq, "lmgwhy": check_lmgwhy, "lmgcheck": check_lmgcheck, "lmgfeel": check_lmgfeel, "lmgstamp": check_lmgstamp, "lmgdo": check_lmgdo, "lmgtier": check_lmgtier, "lmgrefs": check_lmgrefs, "lmgcard": check_lmgcard,
          "skgq": check_skgq, "skgwhy": check_skgwhy, "skgcheck": check_skgcheck, "skgage": check_skgage, "skgstamp": check_skgstamp, "skgdo": check_skgdo, "skgtier": check_skgtier, "skgrefs": check_skgrefs, "skgcard": check_skgcard,
          "sakq": check_sakq, "sakwhy": check_sakwhy, "sakcheck": check_sakcheck, "sakshield": check_sakshield, "sakstamp": check_sakstamp, "sakdo": check_sakdo, "saktier": check_saktier, "sakrefs": check_sakrefs, "sakcard": check_sakcard,
          "tngq": check_tngq, "tngwhy": check_tngwhy, "tngcheck": check_tngcheck, "tngrisk": check_tngrisk, "tngstamp": check_tngstamp, "tnghold": check_tnghold, "tngtier": check_tngtier, "tngrefs": check_tngrefs, "tngcard": check_tngcard,
          "cerq": check_cerq, "cerwhy": check_cerwhy, "cercheck": check_cercheck, "cerrisk": check_cerrisk, "cerstamp": check_cerstamp, "cerdo": check_cerdo, "certier": check_certier, "cerrefs": check_cerrefs, "cercard": check_cercard,
          "halikq": check_halikq, "halikwhy": check_halikwhy, "halikcheck": check_halikcheck, "halikheal": check_halikheal, "halikstamp": check_halikstamp, "halikdo": check_halikdo, "haliktier": check_haliktier, "halikrefs": check_halikrefs, "halikcard": check_halikcard,
          "wikaq": check_wikaq, "wikawhy": check_wikawhy, "wikacheck": check_wikacheck, "wikawords": check_wikawords, "wikastamp": check_wikastamp, "wikatalk": check_wikatalk, "wikatier": check_wikatier, "wikarefs": check_wikarefs, "wikacard": check_wikacard,
          "bigkisq": check_bigkisq, "pusodwhy": check_pusodwhy, "holecheck": check_holecheck, "closeyears": check_closeyears, "bandstamp": check_bandstamp, "letbe": check_letbe, "bulgetier": check_bulgetier, "sashrefs": check_sashrefs, "pusodcard": check_pusodcard,
          "triblame": check_triblame, "tapgrid": check_tapgrid, "triphone": check_triphone}


def validate(scene):
    """Errors for one scene (see the module docstring). Needs scene["type"] to be one of SCENE_TYPES."""
    c = Check(scene)
    missing = [key for key in REQUIRED[scene["type"]] if key not in scene]
    if missing:
        return [f"{c.name}: missing {missing}"]
    if "headline" in scene and not is_text(scene["headline"]):
        c.error("headline", "must be non-empty text")
    if scene["type"] in CHECKS:
        CHECKS[scene["type"]](scene, c)
    check_clips(scene, c)
    check_looks(scene, c)
    check_props(scene, c)
    check_guide(scene, c)
    check_every_beat({k: v for k, v in scene.items() if k != "captions"}, c)
    return c.errors
