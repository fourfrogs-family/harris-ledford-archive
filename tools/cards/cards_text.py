"""The words on Clint's family trading cards (trial, 4 Dec 2026, trading cards chat).

Hand-written, retold in our own words from what the site publishes (Wheel, StoryMap stories) and from
claude/harris-storytelling-review-4dec.md and claude/harris-stories-from-transcripts-4dec.md.
Rules: nobody living, no earlier or later spouses' names, light on death and illness, no quotes from other
members' trees. [[P010|Johnny]] in a back story becomes a link to that person on the Wheel.

Each card: id, role (the word in the corner, like a player's position), branch, pid (the Wheel person, or None), name, years (None = from the Wheel), photo (file in
images/, or None for a drawn stand-in), art (stand-in drawing key), fun (front line), back (story),
stats (label, value) and src (one short source line). Stats "Farthest from home" is worked out by build_cards.py.
"""

BRANCH_CARDS = {
    'harris': {'fun': 'From the New Jersey shore to Bud\u2019s fishing lakes in Ohio.'},   # no tree-only ancestor named as fact
    'lunsford': {'fun': 'From the North Carolina Sandhills to the paper mills of Hamilton.'},
    'ledford': {'fun': 'Clay County, Kentucky, generation after generation.'},
    'gibson': {'fun': 'From Bear Branch in Leslie County, Kentucky.'},
}

CARDS = [
    # ---------------- Harris ----------------
    dict(id='bud', role='Fish hauler', branch='harris', pid='P004', name='Leonard Burt “Bud” Harris',
         photo='P004_Bud-Harris-as-a-young-man_1930.jpg', photo_year='1930',
         fun='Paid a full day’s wage for half a day, because he got that much done.',
         back='Bud left school at Christmas in seventh grade. He milked for his father’s dairy and hauled the milk to '
              'the Coors Dairy, then worked at Alexander Thompson’s mansion on College Hill, washing the leaves of the '
              'banana plants in the glass house and scrubbing the pool tiles. Later he built two fishing lakes and hauled '
              'live fish to stock them.',
         stats=[('Known as', 'Bud'), ('Odd job', 'Banana-leaf washer'), ('Hauled fish', '37 years, 1939 to 1976')],
         src='From John Harris’s family notes and the StoryMap.'),
    dict(id='leonard-s', role='Farm saver', branch='harris', pid='P008', name='Leonard Stenson Harris',
         photo='P008_Leonard-Stenson-Harris-on-a-grey-horse_1930.jpg', photo_year='1930',
         fun='Came east for a sheriff’s sale, bought the farm, and never went back.',
         back='In 1904 the family’s home place on North Bend Road went to a sheriff’s sale after a lawsuit to split it. '
              'Nobody would bid the appraised price. On 28 May, at three in the afternoon, Leonard came in from Washington '
              'State and bought it for $3,750. He stayed in Ohio for good. His father [[P016|Winfield]] had kept the land in '
              'the line once already.',
         stats=[('Big day', '28 May 1904, 3 pm'), ('Price', '$3,750'), ('Lived in', 'Kansas, Washington, Ohio')],
         src='From a 1904 lawyer’s letter in John Harris’s family notes.'),
    dict(id='deacon', role='Pitcher', branch='harris', pid=None, name='Silas Fremont “Deacon” Harris', years='Dunlap, Kansas',
         photo=None, art='pitcher',
         fun='Signed by a big-league scout. Then the horses bolted.',
         back='Deacon pitched for the town team in Dunlap, Kansas, with his brother Isaac on the same side. A big-league scout '
              'signed him, but before training began a runaway team of horses broke his ankle. He became a tall, red-headed '
              'square-dance caller, farmed 240 acres in Chase County, and drove one of the first cars around: a 1914 Maxwell. '
              'He was a son of [[P016|Winfield Scott Harris]].',
         stats=[('Known as', 'Deacon'), ('Position', 'Pitcher'), ('Ride', '1914 Maxwell'), ('Farm', '240 acres, Chase County')],
         src='From John Harris’s family notes.'),
    dict(id='winfield', role='Homesteader', branch='harris', pid='P016', name='Winfield Scott Harris',
         photo='P016_Winfield-Scott-Harris.jpg', photo_year='about 1882',
         fun='Swapped half a Kansas homestead for a quarter of a Cincinnati farm.',
         back='In March 1878, at 26, Winfield and his brother Oscar took up a homestead on the Neosho River in Kansas. When he '
              'moved his family on to the wheat country near Rosalia, Washington, he traded his half of the homestead to Oscar '
              'for Oscar’s share of the home place in Cincinnati. That trade is how the Ohio land stayed in his line.',
         stats=[('Homestead', 'Neosho River, Kansas, 1878'), ('Moved to', 'Rosalia, Washington'), ('Best trade', 'Half a homestead for a quarter farm')],
         src='From the StoryMap’s family stories.'),
    dict(id='stenson', role='Poet', branch='harris', pid='P032', name='John William Stenson',
         photo='P032_John-W-Stenson.jpg', photo_year='about 1858',
         fun='Offered a share of the barbed-wire business. He said no thanks.',
         back='John sailed alone from Liverpool at nineteen, in March 1848, and lived on flour baked over the fire when his '
              'food went mouldy. Years later in DeKalb, Illinois, Joseph Glidden offered him a partner’s share in the new '
              'barbed wire in exchange for his 83-acre farm. He was afraid to risk it, and Glidden became a millionaire. He '
              'once saw Queen Victoria, wrote poems for the papers, and called his first car ride a lamb and a devil combined.',
         stats=[('Born', 'Nottingham, England'), ('Crossing', 'About 40 days, 1848'), ('Saw', 'Queen Victoria'), ('Generations he knew', '7')],
         src='From his own memoir, written 1903 to 1910.'),
    dict(id='lizzie', role='Shopkeeper', branch='harris', pid='P017', name='Lizzie (Stenson) Harris',
         photo='P017_Lizzie-Stenson-known-as-Grandma-Trumbull_1935.jpg', photo_year='1935',
         fun='Didn’t care for farm work, so she ran a drugstore instead.',
         back='[[P032|John William Stenson]]’s daughter married [[P016|Winfield Scott Harris]] in Kansas in 1882, where the '
              'Harris and Stenson lines meet. Left on her own in 1898 and never fond of farm life, she moved to Portland, '
              'Oregon, and ran a drugstore, then a grocery in San Bernardino, California, and bought her own house in Colton.',
         stats=[('Born', 'Milan Township, Illinois'), ('Shops', 'A drugstore and a grocery'), ('Own house', 'Colton, California')],
         src='From John Harris’s family notes.'),
    dict(id='deborah', role='Landowner', branch='harris', pid='P031', name='Deborah (Jennings) Harris',
         photo='P031_Deborah-Jennings-Harris.jpg', photo_year='about 1852',
         fun='Her name is on the 1853 deed to the home place.',
         back='On 15 June 1853 John L. Scott sold the North Bend Road land to Deborah Harris. A lawyer who traced the title '
              'decades later remarked how few hands it had passed through. It stayed in her family, through her grandson '
              '[[P008|Leonard]]’s sheriff’s-sale rescue in 1904 and on.',
         stats=[('Born', 'Reily, Butler County, Ohio'), ('Deed', '15 June 1853'), ('The land', 'North Bend Road, College Hill')],
         src='From the StoryMap’s family stories.'),
    dict(id='silas', role='Militiaman', branch='harris', pid='P061', name='Silas Harris',
         photo=None, art='drum',
         fun='Everything he owned came to $306.72, psalm book included.',
         back='Family tradition says Silas served in the Cumberland County militia in 1776, two years after his neighbours '
              'burned a cargo of tea at Greenwich, New Jersey. The family book says his belongings were valued in 1820 at '
              '$306.72: a psalm book and a pair of steelyards together came to $1.37, and there was an old loom. He left $4 to '
              'each son and the rest to his daughter Margaret.',
         stats=[('Militia', '1776'), ('Estate', '$306.72'), ('Psalm book and steelyards', '$1.37')],
         src='From the StoryMap and the family book (a family tree story).'),
    dict(id='edith', role='Schoolteacher', branch='harris', pid=None, name='Edith Winifred Harris', years='Cincinnati, Ohio',
         photo=None, art='cap',
         fun='Her father paid for college if she kept house. She didn’t. He paid anyway.',
         back='Around 1897 her father offered to pay for the University of Cincinnati as long as Edith kept house for him. She '
              'couldn’t stand it and went back to her mother’s, but he kept paying. She graduated and taught school, '
              'one of the first in the family to finish college.',
         stats=[('College', 'University of Cincinnati'), ('Job', 'Schoolteacher')],
         src='From John Harris’s family notes.'),
    # ---------------- Lunsford ----------------
    dict(id='prettyman', role='Pioneer', branch='lunsford', pid='P051', name='Prettyman Brewer',
         photo=None, art='pine',
         fun='With a first name like Prettyman, who needs a nickname?',
         back='Prettyman was born in Moore County, in the sandhills of North Carolina, in 1787. He took his family west into '
              'the hills of east Tennessee, where his son [[P038|Howell]] was born in 1822, and the Brewers kept moving on '
              'toward the Kentucky hills where Lucy would be born.',
         stats=[('Born', 'Moore County, North Carolina'), ('Moved to', 'Hawkins County, Tennessee'), ('Name', 'One of a kind on the Wheel')],
         src='From the Wheel and the StoryMap.'),
    dict(id='blacksnake', role='Mountain man', branch='lunsford', pid=None, name='“Black Snake John” Brewer', years='Peach Orchard Mountain',
         photo=None, art='mountain',
         fun='Lived on top of Peach Orchard Mountain and never ducked an argument.',
         back='In 1906 Lucy, about fifteen, rode behind her father [[P022|Joseph]] to a Baptist meeting. A distant cousin known '
              'as Black Snake John insisted they come home with him, up Peach Orchard Mountain. He and Joseph argued religion '
              'far into the night, and Lucy would have gone home if she could have found her way down the mountain in the dark.',
         stats=[('Known as', 'Black Snake John'), ('Home', 'Peach Orchard Mountain, Kentucky'), ('Favourite sport', 'Arguing religion')],
         src='From the StoryMap’s family stories, as Lucy told it.'),
    dict(id='lucy', role='Cook and soprano', branch='lunsford', pid='P011', name='Lucy (Brewer) Lunsford',
         photo='P011_Lucy-Brewer-Lunsford-on-her-100th-birthday_1991.jpg', photo_year='1991',
         fun='Made hoe-cakes at seven and never stopped cooking.',
         back='When her parents came in from gathering corn, seven-year-old Lucy had hoe-cakes ready on the fire, and she said '
              'she’d been cooking ever since. At seventeen, walking with her sister to a singing school, she saw '
              '[[P010|Johnny Lunsford]] and made up her mind about him. In 1991 she turned 100 in Hamilton, with 135 guests '
              'from nine states.',
         stats=[('Born', 'A log cabin on Sand Lick'), ('Voice', 'Soprano'), ('At her 100th', '135 guests, 9 states')],
         src='From the StoryMap and Lucy’s own story.'),
    dict(id='joseph', role='Preacher', branch='lunsford', pid='P022', name='Joseph Brewer',
         photo=None, art='fork',
         fun='A Baptist preacher who promised the neighbours a dance.',
         back='Joseph and [[P023|Dolly]] started married life in a one-room log cabin on Sand Lick. When neighbours helped him '
              'build a new house over the hill, Joseph, a deeply religious man, promised them a dance when it was done, which '
              'his children thought most unlike him. He also taught singing schools with a tuning fork, and his daughter '
              '[[P011|Lucy]] sang soprano.',
         stats=[('Job', 'Ordained Baptist minister'), ('Side job', 'Singing-school teacher'), ('First home', 'One-room log cabin')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='johnw', role='Mill man', branch='lunsford', pid='P010', name='John W. Lunsford',
         photo='P010-P011_John-and-Lucy-Lunsford.jpg', photo_year='about 1914',
         fun='Wouldn’t get in the rescue boat till every family was out.',
         back='In the 1913 flood in Hamilton, with [[P011|Lucy]] about to have their first baby, she was lifted out of the '
              'kitchen window into a boat. Johnny stayed to help a neighbour hoist a piano onto chairs, and would not leave '
              'Summer Street until every family was out. He went on to work at the paper mill.',
         stats=[('Known as', 'Johnny'), ('Married', 'Lucy Brewer, 1912'), ('Work', 'Paper mill, Hamilton'), ('Last off', 'Summer Street, 1913')],
         src='From Lucy’s own story.'),
    # ---------------- Ledford ----------------
    dict(id='tommy', role='Carpenter', branch='ledford', pid='P012', name='Thomas “Poppy” Ledford',
         photo='P012_Thomas-Poppy-Ledford.jpg', photo_year='about 1930',
         fun='A carpenter with thirteen children to build for.',
         back='Tommy, known to the family as Poppy, was a carpenter in the Clay County hills. He and [[P013|Bertha]] married in '
              '1922 and raised thirteen children, moving between Big Creek, Goose Rock and the country around them.',
         stats=[('Known as', 'Poppy'), ('Trade', 'Carpenter'), ('Children', '13, with Bertha')],
         src='From the Wheel and the census pages.'),
    dict(id='bertha', role='Granny', branch='ledford', pid='P013', name='Bertha (Burns) Ledford',
         photo='P013_Bertha-Granny-Burns.jpg', photo_year='about 1933',
         fun='Granny to a very, very big family.',
         back='Bertha was born at Brutus in Clay County, Kentucky, and married [[P012|Tommy Ledford]] in 1922. Together they '
              'raised thirteen children in the hills around Big Creek.',
         stats=[('Known as', 'Granny'), ('Born', 'Brutus, Clay County'), ('Children', '13, with Tommy')],
         src='From the Wheel.'),
    dict(id='carl', role='Trucker', branch='ledford', pid='P006', name='Carl Ledford',
         photo='P006_Carl-Ledford_1960.jpg', photo_year='1960',
         fun='Driving a truck at sixteen, coon hunting on his nights off.',
         back='Carl was already driving a truck at sixteen, in 1950, and drove over the road most of his life. He belonged to '
              'the Butler County Coon Hunters Association. He and [[P007|Mildred]] made the move north from the Kentucky hills '
              'to Ohio.',
         stats=[('Job', 'Over-the-road trucker'), ('Club', 'Butler County Coon Hunters'), ('Behind the wheel', 'From age 16')],
         src='From the Wheel and the family’s records.'),
    # ---------------- Gibson ----------------
    dict(id='dave', role='Leslie County', branch='gibson', pid='P014', name='Dave Gibson',
         photo='P014_Dave-Gibson.jpg', photo_year='about 1911',
         fun='Granny Mildred’s father, from the Kentucky hills.',
         back='David Gibson was born in Kentucky in 1881 and married in Leslie County in 1916. He was still living in Leslie '
              'County in 1950, and his daughter [[P007|Mildred]] grew up there before she married Carl Ledford.',
         stats=[('Known as', 'Dave'), ('Home', 'Leslie County, Kentucky'), ('Married', '1916')],
         src='From the Wheel.'),
]

# The last pocket of a short deck invites a story (Halley, 4 Dec 2026: keep the Gibson deck short and add this).
ADD_STORY = {'gibson': 'Know a Gibson story? Share it'}
