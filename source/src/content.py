# -*- coding: utf-8 -*-
"""Contenu du site. Règle du projet : n'affirmer que ce qui est visible ou confirmé par Cuisine Aube.
Version 12 : textes passés au juge exigeant (31 déc. 2026). « nous » = Cuisine Aube ; pieds et pouces ; aucun nom de logiciel."""
TEL='438 630-0841'; TELH='+14386300841'; MAIL='jonathan@cuisineaube.ca'

# ---- les 8 cuisines modélisées dans Blender (chiffres relevés dans les fichiers)
K3=[
 dict(s='arche',w='ARCHE',t='Armoires shaker blanches et îlot de chêne',st='Classique',go='Cuisine blanche à îlot de chêne et niche en arche',n=655,led=9.5,room=(8.6,6.0),isl=(3.92,1.05),isln='Îlot',
  short="Une niche en arche s'éclaire derrière un îlot de chêne de près de treize pieds, sous les poutres.",
  say="L'îlot est assez long pour cuisiner à plusieurs sans se marcher sur les pieds, face à l'arche éclairée.",
  mats=[('chene_placage','Chêne à veines droites'),('quartz_blanc','Quartz blanc veiné'),('carrelage_60x60','Carreaux du plancher, 24 × 24 po')],
  rend=[("Vue d'angle",9/16),('Vue large',16/9),('La pièce, vue du dessus',18/14),('Vue de face',16/9),('La niche en arche',9/16),("Le côté de l'îlot, en quartz",9/16),('Le coin café',9/16)],
  real=('arche','Blanc et chêne',['cathedrale-4','cathedrale-5']),film=True),
 dict(s='noyer',w='NOYER',t='Noyer et laiton',ix='Poignées de laiton et coin café derrière ses portes',st='Moderne',go='Cuisine en noyer et laiton',n=400,led=20.8,room=(5.2,5.6),isl=(2.38,1.00),isln='Îlot',
  short="Les poignées de laiton ressortent sur le noyer. Le quartz de l'îlot descend jusqu'au plancher d'un côté, et le coin café se cache derrière ses portes.",
  say="Le soir, vous éteignez tout, sauf les DEL qui éclairent le plancher au pied de l'îlot.",
  mats=[('noyer_facades','Noyer à veines horizontales'),('noyer_etageres','Noyer des tablettes du coin café'),('quartz_blanc_calacatta','Quartz blanc veiné'),('sol_pierre_claire','Plancher de pierre claire')],
  rend=[("L'îlot",16/9),('Vue large',16/9),('Le coin café ouvert',16/9),('Le coin café fermé',16/9),("Les tiroirs de l'îlot et leurs poignées de laiton",16/9)],
  real=('daniel','Chez Daniel',['daniel-1','daniel-5']),film=False),
 dict(s='onyx',w='ONYX',t='Îlot en onyx rétroéclairé',st='Moderne',go='Cuisine à îlot en onyx rétroéclairé',n=219,led=2.5,room=(5.8,6.0),isl=(2.6,1.05),isln='Îlot',
  short="La pierre s'allume de l'intérieur : le dessus et les deux côtés de l'îlot deviennent lumineux.",
  say="Une fois allumé, l'îlot en onyx éclaire la cuisine comme une lampe.",
  mats=[('quartz_onyx_lumineux','Onyx rétroéclairé'),('chene_ilot_vertical','Lames de chêne'),('poutres_bois_fonce','Bois foncé des poutres'),('credence_marbre_blanc','Marbre blanc')],
  rend=[('De face, onyx allumé',16/9),('De face, onyx éteint',16/9),("L'angle, onyx allumé",16/9),("L'angle, onyx éteint",16/9)],
  real=('olivier','Chez Olivier',['olivier-1']),film=False),
 dict(s='quartz',w='QUARTZ',t='Armoires blanches et quartz noir veiné',st='Moderne',go='Cuisine blanche et quartz noir veiné',n=346,led=15.6,room=(5.0,5.0),isl=(1.72,0.96),isln='Îlot',
  short="Le même quartz noir à grandes veines couvre l'îlot, le comptoir et le dosseret.",
  say="Les armoires sont toutes blanches : en entrant, vos yeux vont droit aux veines du quartz.",
  mats=[('quartz_noir_veine','Quartz noir veiné'),('carrelage_60x60','Carreaux du plancher, 24 × 24 po')],
  rend=[("Vue d'angle",9/16),('Vue large',16/9),('La pièce, vue du dessus',1),('Vue de face',16/9),('Le mur de la cuisinière',16/9),("L'îlot devant la fenêtre",9/16),("Le côté de l'îlot, en quartz noir",9/16)],
  real=('quartznoir','Quartz noir',['quartznoir-8','quartznoir-10']),film=True),
 dict(s='foret',w='FORÊT',t='Vert forêt et marbre noir',st='Moderne',go='Cuisine vert forêt et marbre noir',n=172,led=3.9,room=(10.0,7.0),isl=(2.46,0.96),isln='Îlot',
  short="Le plancher est en marbre noir, les armoires du haut sont gris-beige, et le bout de l'îlot s'arrondit, avec des tablettes.",
  say="Au bout de l'îlot, les tablettes arrondies gardent vos livres de recettes à portée de main.",
  mats=[('marbre_noir_marquina','Marbre noir veiné'),('carreaux_metro_noir_brillant','Carreaux métro noirs'),('quartz_blanc_calacatta','Quartz blanc veiné'),('parquet_chene_vannerie','Parquet en damier')],
  rend=[('Vue de face',16/9)],real=('vert','Vert forêt et marbre noir',['vert-2']),film=False),
 dict(s='ligne',w='LIGNE',t='Une cuisine en noyer sur un seul mur',st='Moderne',go='Cuisine en noyer sans poignées, sur un seul mur',n=299,led=16.8,room=(5.2,4.4),isl=(2.32,0.95),isln='Îlot',
  short="Les armoires du bas sont en noyer, celles du haut sont blanches, et aucune n'a de poignée. L'îlot leur fait face, avec du quartz sur ses deux côtés.",
  say="Depuis l'îlot, tout le mur est devant vous, du coin café au garde-manger.",
  mats=[('noyer_placage','Noyer à veines verticales'),('quartz_blanc','Quartz blanc veiné'),('carrelage_60x60','Carreaux du plancher, 24 × 24 po')],
  rend=[("Vue d'angle",9/16),('Vue large',16/9),('La pièce, vue du dessus',1),('Vue de face',16/9),('Le coin café ouvert',9/16),('Le coin café fermé',9/16),('Les DEL au ras du plancher',9/16)],
  real=None,film=True),
 dict(s='chene',w='CHÊNE',t='Un coin café dans un mur de chêne',st='Moderne',go='Cuisine en chêne et pierre veinée',n=307,led=4.7,room=(4.8,4.6),isl=None,isln=None,
  short="Les portes du coin café rentrent dans l'armoire dès que vous les ouvrez. En face, le comptoir avance dans la pièce, et sa pierre descend jusqu'au plancher.",
  say="Quand les portes du mur de chêne se referment, le coin café disparaît et la cuisine reste dégagée.",
  mats=[('chene_placage','Chêne à veines droites'),('pierre_onyx',"Pierre veinée d'or"),('parquet_chene','Plancher de chêne'),('carrelage_60x60','Carreaux du plancher, 24 × 24 po')],
  rend=[("Vue d'angle",9/16),('Vue large',16/9),('La pièce, vue du dessus',1),('Vue de face',16/9),('Le mur du coin café',16/9),('Le coin café ouvert',9/16),('Le coin café fermé',9/16),('Le coin café, vu de près',9/16)],
  real=('onyxdore','Chêne et pierre veinée',['onyxdore-1','onyxdore-7']),film=False),
 dict(s='clair',w='CLAIR',t='Chêne clair et quartz blanc',st='Entre classique et moderne',go='Cuisine blanche et chêne clair',n=252,led=3.0,room=(4.8,4.6),isl=None,isln=None,
  short="Les armoires sont blanches en haut, en chêne clair en bas, et le comptoir de quartz blanc avance dans la pièce.",
  say="La fenêtre est juste au-dessus de l'évier : vous faites la vaisselle en regardant dehors.",
  mats=[('chene_placage','Chêne à veines droites'),('quartz_blanc','Quartz blanc veiné'),('parquet_chene','Plancher de chêne'),('carrelage_60x60','Carreaux du plancher, 24 × 24 po')],
  rend=[("Vue d'angle",9/16),('Vue large',16/9),('La pièce, vue du dessus',1),('Vue de face',16/9),('Les tiroirs de la péninsule et son côté en quartz',9/16),('Le robinet devant la fenêtre',9/16)],
  real=('caroline','Chez Caroline',['caroline-2','caroline-3']),film=False),
]
GL={'sol':'Au ras du plancher','cafe':'Coin café','haut':'Sous les armoires','gauche':'Mur de gauche','susp':'Suspensions','jour':'Lumière du jour','onyx':"Îlot en onyx"}
GLK={('arche','cafe'):'Arche et vitrines',('noyer','susp'):'Suspension et plafond',('foret','susp'):'Éclairage sur rail',('clair','gauche'):'Côté cuisinière',('clair','haut'):'Côté évier',('chene','gauche'):'Comptoir de gauche',('onyx','susp'):'Suspension'}

# ---- les cuisines réalisées, en photo
P=[
 dict(id='daniel',h='Chez Daniel',meta=['Moderne'],k3='noyer',d="On s'assoit à quatre à l'îlot de Daniel, et son coin café se cache derrière des portes escamotables. Les armoires du bas sont en noyer foncé, celles du haut blanches et sans poignées.",
  ph=[('daniel-1',1284,1590,"Îlot en noyer foncé à comptoir blanc, quatre tabourets noirs, longue suspension et DEL allumées au ras du plancher","L'îlot et ses quatre tabourets"),('daniel-2',1284,1586,"Vue d'angle de l'îlot, du réfrigérateur dans sa colonne de noyer et des armoires hautes blanches","L'îlot, vu d'angle"),('daniel-3',1276,1600,"Allée de travail entre l'îlot et la cuisinière, DEL qui éclairent le plancher des deux côtés","Entre l'îlot et la cuisinière, les DEL au ras du plancher"),('daniel-4',1600,916,"Vue large depuis la porte-patio : coin café ouvert, îlot, cuisinière et tiroirs en noyer","Vue large, coin café ouvert"),('daniel-5',1066,1600,"Coin café en noyer, portes ouvertes, tablettes éclairées par des DEL verticales, cafetières sur le comptoir","Le coin café"),('daniel-6',900,1600,"Coin café fermé : des portes blanc cassé affleurantes, sans poignées, cachent les tablettes","Le coin café fermé"),('daniel-7',900,1600,"Coin café ouvert : tablettes en noyer éclairées, machine à espresso rouge et grille-pain","Le coin café ouvert")]),
 dict(id='caroline',h='Chez Caroline',meta=['Entre classique et moderne','Saint-Jérôme'],k3='clair',av='Lire le témoignage de Caroline',d="Les armoires du haut sont blanches et sans poignées, celles du bas en chêne clair, comme l'étagère ouverte. Le quartz blanc veiné d'or couvre le comptoir et le dosseret.",
  ph=[('caroline-2',1280,1600,"Coin cuisinière : hotte en inox, armoires blanches, DEL continue sous les armoires, grille-pain sur le comptoir","Autour de la cuisinière"),('caroline-4',1280,1600,"Dosseret en quartz blanc veiné d'or sous une DEL, robinet en acier brossé devant la fenêtre, bas en chêne clair","Le dosseret et le robinet"),('caroline-3',1280,1600,"Armoires hautes blanches et étagère ouverte en chêne avec plante, chat noir décoratif et bougies","L'étagère ouverte en chêne")]),
 dict(id='olivier',h='Chez Olivier',meta=['Moderne','Saint-Calixte'],k3='onyx',av="Lire le témoignage d'Olivier",d="L'onyx rétroéclairé couvre le dessus de l'îlot et descend jusqu'au plancher. Les tiroirs sont en chêne massif, avec des poignées noires. De son projet, Olivier retient qu'il n'y a eu ni jargon ni surprise.",
  ph=[('olivier-1',904,1600,"Îlot en onyx rétroéclairé, veines dorées qui brillent de l'intérieur, tiroirs en chêne et luminaires en cage suspendus aux poutres","L'îlot en onyx rétroéclairé")]),
 dict(id='onyxdore',h='Chêne et pierre veinée',meta=['Moderne'],k3='chene',d="Les armoires du bas sont en chêne, celles du haut sont blanc cassé. Entre les deux, la pierre beige à veines d'or couvre le comptoir et le dosseret. Le coin café se cache derrière ses portes, et le cellier à vin est encastré sous le comptoir.",
  ph=[('onyxdore-1',900,1600,"Comptoir de pierre beige veinée qui descend jusqu'au plancher, armoires du bas en chêne, cellier à vin vitré, étagères ouvertes en chêne","Le comptoir de pierre et le cellier"),('onyxdore-2',900,1600,"Comptoir et dosseret en pierre beige à veines dorées, micro-ondes encastré sous une DEL, ustensiles en bois","Le dosseret en pierre veinée"),('onyxdore-7',1275,1700,"Mur de chêne : coin café ouvert avec machine à espresso et tasses sur les tablettes, tiroirs, dosseret en pierre beige","Le coin café, portes ouvertes"),('onyxdore-3',900,1600,"Coin cuisinière : plaque vitrocéramique, cocotte verte, dosseret en pierre veinée et DEL sous les armoires","Autour de la cuisinière"),('onyxdore-4',900,1600,"Main qui ouvre une armoire haute blanche au-dessus d'une DEL encastrée, vase et moulins sur la pierre beige","Les DEL sous les armoires")]),
 dict(id='arche',h='Blanc et chêne',meta=['Classique'],k3='arche',d="Sous un plafond cathédrale aux poutres de bois, une niche en arche s'ouvre entre deux vitrines éclairées. L'îlot est en chêne clair, les armoires shaker sont blanches, et la hotte blanche porte une bande de chêne à sa base.",
  ph=[('cathedrale-4',1200,1600,"Vue large : armoires blanches, îlot en chêne clair à comptoir blanc, poutres de bois et plafond cathédrale","L'îlot de chêne et la hotte blanche"),('cathedrale-5',1600,1200,"Le mur buffet : niche en arche, vitrines éclairées, armoires shaker blanches et îlot en chêne","La niche en arche, entre deux vitrines éclairées")]),
 dict(id='quartznoir',h='Quartz noir',meta=['Moderne'],k3='quartz',d="Les armoires blanches montent jusqu'au plafond. Le quartz noir à grandes veines couvre le comptoir, le dosseret et l'îlot, sous des suspensions bleu-gris.",
  ph=[('quartznoir-8',1275,1592,"Îlot en quartz noir à grandes veines blanches, dosseret et comptoir assortis, armoires blanches jusqu'au plafond","L'îlot et le dosseret assorti"),('quartznoir-9',1275,850,"Armoires blanches qui montent jusqu'au plafond en pente, suspensions coniques bleu-gris, fenêtre et dosseret en quartz noir","Les armoires jusqu'au plafond"),('quartznoir-11',1200,1600,"Cuisinière noire devant le dosseret en quartz noir veiné, armoires blanches jusqu'au plafond","Le dosseret et la cuisinière"),('quartznoir-10',1123,1700,"Îlot en quartz noir à grandes veines blanches, évier et dosseret assorti au fond, armoires blanches","L'îlot vu de près")]),
 dict(id='marbre',h='Quartz blanc veiné',meta=['Moderne'],k3=None,d="Le quartz blanc veiné descend le long de l'îlot jusqu'au plancher, et le dosseret monte jusqu'au plafond autour de la fenêtre. Les armoires du haut sont blanches et lustrées. Celles du bas sont gris graphite, comme l'armoire du réfrigérateur.",
  ph=[('marbre-1',1280,1600,"Îlot en quartz blanc veiné jusqu'au plancher, réfrigérateur inox à écran, armoires hautes blanches et bas graphite, fenêtre sur les arbres","L'îlot en quartz veiné"),('marbre-2',1400,788,"Vue basse sur la cuisinière inox, le dosseret blanc veiné, la hotte et le réfrigérateur à écran","Le dosseret blanc veiné")]),
 dict(id='noyerblanc',h='Noyer et quartz blanc',meta=['Moderne'],k3=None,d="Les portes ont de fines poignées, et une bande de DEL éclaire tout le comptoir. Le quartz blanc veiné couvre le comptoir et le dosseret.",
  ph=[('noyerblanc-2',1200,1600,"Armoires hautes blanches, bas en noyer, DEL sous les armoires et au ras du plancher, carrelage ardoise, réfrigérateur inox","Les DEL au ras du plancher")]),
]
CINE=[('daniel','Chez Daniel',.84,'Moderne',"Le soir, une longue suspension éclaire l'îlot de noyer, et des DEL éclairent le plancher.",'daniel-1'),
 ('caroline','Chez Caroline',.9,'Entre classique et moderne · Saint-Jérôme',"Caroline a choisi entre trois options, et son budget a été respecté.",'caroline-2'),
 ('olivier','Chez Olivier',.9,'Moderne · Saint-Calixte',"Dans cette maison de bois, l'îlot en onyx s'allume de l'intérieur.",'olivier-1'),
 ('onyxdore','Chêne et pierre veinée',.85,'Moderne',"Le coin café se range dans le mur de chêne, et le cellier à vin sous le comptoir de pierre.",'onyxdore-1'),
 ('arche','Blanc et chêne',.84,'Classique',"L'îlot est en chêne clair, sous un plafond cathédrale traversé de poutres.",'cathedrale-4'),
 ('quartznoir','Quartz noir',.88,'Moderne',"Les armoires blanches montent jusqu'au plafond, même là où il est en pente.",'quartznoir-9'),
 ('marbre','Quartz blanc veiné',.88,'Moderne',"Le quartz blanc veiné habille l'îlot, jusque sur ses côtés.",'marbre-1'),
 ('noyerblanc','Noyer et quartz blanc',.84,'Moderne',"Le noyer est en bas, le blanc en haut, et une bande de DEL éclaire le plancher au pied des armoires.",'noyerblanc-2')]

FAQ=[
 ("Que fait Cuisine Aube ?","Nous concevons et réalisons des cuisines haut de gamme dans le Grand Montréal, les Laurentides, Lanaudière et la Montérégie : le plan en 3D, les armoires, les comptoirs et l'éclairage intégré. Une seule équipe s'occupe de votre projet, de la démolition à la finition."),
 ("Combien coûte une cuisine ?","Vous le saurez avant de vous engager. À la consultation, qui est gratuite, vous nous dites votre budget et nous vous disons ce qu'il permet, selon la taille de la cuisine, le genre de matériaux et les travaux à faire. Vous recevez ensuite une soumission chiffrée, et elle ne vous engage à rien."),
 ("Combien de temps dure un projet ?","En moyenne, un projet complet prend de 4 à 8 semaines, de la conception à l'installation. Comme une seule équipe s'occupe de tout, vous n'avez pas plusieurs entrepreneurs à coordonner."),
 ("Comment se déroule un projet ?","En trois étapes. D'abord la consultation, qui est gratuite : vous nous présentez votre espace, vos idées et votre budget, et vous recevez une soumission qui ne vous engage à rien. Si elle vous convient, nous passons au design : nous dessinons votre cuisine en plan et en 3D, nous vous montrons les matériaux, et vous choisissez. Enfin les travaux, où vous parlez à la même personne jusqu'à la dernière finition."),
 ("Peut-on voir sa cuisine avant les travaux ?","Oui. Le plan 3D fait partie de l'étape de design : vous choisissez l'aménagement et les matériaux avant qu'on démolisse quoi que ce soit."),
 ("Les cuisines 3D de ce site sont-elles de vraies cuisines ?","Non. Ce sont des modèles pour vous donner des idées, et il y manque parfois l'évier, la cuisinière ou le réfrigérateur. Sept des huit cuisines à visiter s'inspirent de projets que nous avons réalisés, et vous en verrez les photos au bas de leur page. La cuisine Ligne, elle, est une idée. Pour votre projet, le plan 3D est celui de votre cuisine."),
 ("Je ne sais pas quel style choisir. Pouvez-vous m'aider ?","Oui, et c'est très courant. Nous vous montrons des matériaux, nous parlons de vos goûts et de votre mode de vie, puis nous vous présentons votre cuisine en 3D. Avant de nous appeler, regardez les cuisines de ce site, de la plus classique à la plus moderne, et notez celles qui vous plaisent."),
 ("Qu'est-ce que l'éclairage DEL intégré ?","Des bandes lumineuses intégrées aux armoires, sans fil apparent : au ras du plancher, sous les armoires du haut, dans le coin café ou le garde-manger. Vous les contrôlez avec votre téléphone. Dans les cuisines 3D de ce site, vous pouvez les allumer une à une et choisir une lumière plus chaude ou plus froide."),
 ("Dans quelles régions travaillez-vous ?","Dans le Grand Montréal, dont Brossard, Pierrefonds et Saint-Lazare, ainsi que dans les Laurentides, dans Lanaudière et en Montérégie. En cas de doute, appelez au 438 630-0841."),
 ("Comment prendre rendez-vous ?","Par téléphone au 438 630-0841, par courriel à jonathan@cuisineaube.ca ou avec le formulaire de cuisineaube.ca. Nos heures : du lundi au vendredi de 9 h à 17 h, le samedi sur rendez-vous."),
]
# les étapes : le texte complet (page Méthode), ce que le client a à la fin, et une version courte (accueil)
STEPS=[
 ('Consultation gratuite',"Vous nous présentez votre espace, vos idées et votre budget. Nous regardons ensemble ce que ce budget permet, puis nous vous remettons une soumission.","Une soumission, que vous êtes libre d'accepter ou de refuser"),
 ('Design et planification',"Si la soumission vous convient, nous dessinons votre cuisine en plan, puis en 3D, et nous vous montrons les matériaux. C'est le moment de changer d'idée : tout est décidé avant les travaux.","Votre cuisine en plan et en 3D, avec ses matériaux"),
 ('Travaux',"La même équipe prend en charge le chantier, de la démolition à la finition, et vous parlez toujours à la même personne.","Votre cuisine, terminée"),
]
STEPS0=["Vous nous présentez votre espace, vos idées et votre budget.","Vous voyez votre cuisine en 3D et vous choisissez les matériaux.","Nous faisons tout, de la démolition à la finition, et vous parlez toujours à la même personne."]
# le mot d'une cliente, recopié du site de Cuisine Aube (section Témoignages, lue le 30 déc. 2026)
AVIS=("Trois options claires, un budget respecté, et une cuisine qui dépasse nos attentes.",'Caroline','Saint-Jérôme')
FORM='https://www.cuisineaube.ca/fr#contact'
EXTRA_ALT={'vert-2':"Bout arrondi d'un îlot vert foncé, avec deux tablettes, un comptoir blanc et un plancher noir à veines blanches, photographié pendant les travaux"}
