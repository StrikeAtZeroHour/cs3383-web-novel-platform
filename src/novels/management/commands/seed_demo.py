"""Seed the database with realistic demo data.

Usage:
    python manage.py seed_demo

Idempotent: safe to run repeatedly. Creates categories, tags, an admin and six
demo users, nine published novels (English text, several chapters each),
favorites, ratings, comments in many languages, a discussion board, follows,
reading progress, outline items, notifications and reports.

The mixed-language comments are deliberate: they exercise the "Translate"
button on the chapter page and make the reader look like a real international
platform rather than a template.
"""

import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from interaction.models import (
    Comment,
    Discussion,
    DiscussionReply,
    Favorite,
    Follow,
    Notification,
    OutlineItem,
    Rating,
    ReadingProgress,
    Report,
)
from novels.models import Category, Chapter, Novel, Tag
from novels.services import NovelService

CATEGORIES = [
    # English labels; translations live in locale/<lang>/LC_MESSAGES/django.po
    _('Fantasy'),
    _('Science Fiction'),
    _('Mystery'),
    _('Romance'),
    _('Urban'),
    _('Historical'),
]

TAGS = [
    'magic-realist', 'slow-burn', 'space-opera', 'whodunit', 'found-family',
    'second-chance', 'city-life', 'cold-war', 'lighthouse', 'ai',
    'unreliable-narrator', 'tea-shop',
]

# ---------------------------------------------------------------------------
# Users: password is the same demo password for everyone except admin.
# ---------------------------------------------------------------------------
ADMIN = 'admin'
ADMIN_PASSWORD = 'admin12345'
DEMO_PASSWORD = 'demo12345'

USERS = {
    # username: (nickname, bio)
    'alice': ('Alice Chen', 'Fantasy and science-fiction writer. Loves lighthouses and distant moons.'),
    'bob': ('Bob Lindqvist', 'Mystery reader turned author. I write about quiet streets and loud secrets.'),
    'carol': ('Carol Okafor', 'Historical and fantasy novelist. Tea, old maps, and unreliable narrators.'),
    'dave': ('Dave Rivera', 'Urban and romance writer. I write in cafés, mostly about cafés.'),
    'erin': ('Erin Sullivan', 'Reader first, writer second. Here for slow-burn romance and found family.'),
    'frank': ('Frank Nakamura', 'Scientists, ships, and the space between them.'),
}

# ---------------------------------------------------------------------------
# Novels. Each chapter is (title, [paragraphs]); paragraphs are joined by a
# blank line on save, so every chapter reads as real prose.
# ---------------------------------------------------------------------------
NOVELS = [
    {
        'title': 'The Lantern Keeper',
        'author': 'alice',
        'category': _('Fantasy'),
        'summary': (
            'A girl inherits a lighthouse that guides lost souls home — but the '
            'light has been dark for forty years, and the sea remembers.'
        ),
        'status': Novel.Status.ONGOING,
        'tags': ['lighthouse', 'magic-realist', 'found-family'],
        'views': 4820,
        'chapters': [
            ('The First Light', [
                'The lamp had not been lit for forty years, and still the town kept the key hanging on a nail by the harbourmaster\'s door.',
                'Mara was eleven the first time she saw it: a brass key the size of her hand, green at the edges where the salt had eaten it. Her grandmother would not say what door it opened. "When the keeper is ready," she said, "the keeper will know."',
                'Then her grandmother died in April, quietly, in a bed she had made herself, and the town sent for Mara because there was no one else left to send for.',
                'The lighthouse stood at the end of the long grey spit that split the harbour in two. From the road it looked like a thumb pressed into the sky. From the door — which the key opened on the first try, without a sound — it looked like a house someone had left in a hurry.',
                'Dust on every sill. A kettle on the stove. Two cups, one of them still ringed where the tea had dried.',
                'In the corner of the lamp room, a girl was sitting on the floor with her knees drawn up, looking out at the sea. Mara thought at first that she had broken in. Then the girl turned, and Mara saw that the sea was looking back through her.',
                '"You\'re late," the girl said.',
            ]),
            ('A Visitor From the Fog', [
                'At midnight a boat arrived, rowed by no one at all.',
                'Mara heard it before she saw it: the steady knock of oars against the hull, the creak of a seat under weight, the small wet slap of the bow meeting the shingle. She had left the door open. She had been told, when she was very small, that a keeper never closes a door the sea can reach.',
                'The fog came up the beach like a held breath. A figure stepped out of it and stood at the foot of the path, wearing a coat that was far too heavy for the weather and a hat that hid a face.',
                '"Is the light lit?" the figure asked. The voice was neither old nor young. It sounded like several people saying the same word at once.',
                '"Not yet," Mara said. "Nobody told me how."',
                'The figure considered this for a long moment, and then laughed — a dry, kind laugh, the sort a grandfather gives when a child says something unexpectedly true. "Forty years," it said. "Forty years, and the one who inherits you cannot even find the matches."',
                'It came up the path and took the matches from the top shelf, where she could not reach, and set them in her palm.',
            ]),
            ('The Second Cup', [
                'The tea was cold, but the girl on the floor of the lamp room drank it anyway.',
                '"What are you?" Mara asked.',
                'The girl held the cup in both hands and thought about it for long enough that Mara began to think she would not answer. "I\'m the one who stayed," she said at last. "Every keeper since the first one has a name on the water. When your grandmother looked out at night, she saw me. When you look out now, you see me. That\'s the arrangement."',
                '"That doesn\'t make any sense."',
                '"Most true things don\'t," the girl said, and drank.',
                'That night Mara lit the lamp for the first time. The flame was small and blue at first, and then it grew, and the beam swung out across the harbour, and somewhere far out on the black water a ship changed course.',
                'The girl on the floor smiled. "There," she said. "Now you\'ve done it. Now they know where we are."',
            ]),
            ('What the Sea Kept', [
                'The first ship to answer the light came in the morning, with three men on deck who had no business being alive.',
                'The harbourmaster counted them twice. "The *Merrow* went down in \'04," he said. "My father saw her go." The men said nothing. They stepped onto the beach with their boots dry and their faces as calm as Sunday, and they walked up the path to the lighthouse like people coming home.',
                'Mara met them at the door. She had been told, when she was very small, that a keeper never turns away the sea, and she had already learned the second half: the sea always comes back for what it is owed.',
                '"We heard the light," the oldest of them said. "It\'s been a long time since anyone heard the light."',
                '"Where have you been?" Mara asked.',
                'The man looked at the girl on the floor of the lamp room, who was looking at the sea, and he said: "That depends on who you ask."',
            ]),
            ('The Bell at the Bottom', [
                'There is a bell at the bottom of the bay, and it rings when the light is wrong.',
                'Mara learned this from the harbourmaster, who learned it from his father, who learned it from nobody at all. It rang on the night her grandmother died. It rang the night the *Merrow* went down. It had not rung for forty years, because for forty years there had been no keeper, and a dark light is worse than no light at all.',
                'It rang again on the night of the storm.',
                'She was up in the lamp room when the beam stuttered, blue and then white, and every window in the house shook, and the girl on the floor stood up for the first time since Mara had found her.',
                '"They\'re calling you," the girl said.',
                '"Who?"',
                'The girl looked at her, and for a moment she looked older than the lighthouse, older than the town, older than the sea. "You\'ll know them when you see them," she said, and opened the door.',
                'Outside, the fog was full of lights.',
            ]),
        ],
    },
    {
        'title': 'Signal from Ganymede',
        'author': 'alice',
        'category': _('Science Fiction'),
        'summary': (
            'A lone engineer on a mining station receives a message that should '
            'not exist — signed with her own name.'
        ),
        'status': Novel.Status.ONGOING,
        'tags': ['space-opera', 'ai', 'slow-burn'],
        'views': 3150,
        'chapters': [
            ('Ping', [
                'The console blinked once every eleven minutes. Exactly.',
                'Irene Kubo had been on Callisto Station for four hundred and twelve days, and in that time she had learned to measure her life in small certainties: the hum of the recyclers at three, the smell of solder before the coffee, the eleven-minute gap between the console\'s blinks.',
                'Eleven minutes is not a natural interval. It is a message, or a stress fracture, or a hallucination produced by too many days of recycled air. She had ruled out the hallucination first, because she had not slept in three days and would have been happy about it.',
                'On the four hundred and thirteenth day, the console stopped blinking and began to print.',
                'The message was forty-one words long. It was in standard written English. It was addressed to her by a name no one on Callisto used.',
                'It was signed, in her own handwriting, with her own initials.',
            ]),
            ('The Long Way Round', [
                'There were two ways to answer the console and one of them was honest.',
                'The dishonest way was to tell Central that the signal was instrument noise and let them file it, and go back to the recyclers and the solder and the eleven-minute certainty. The honest way was to send the forty-one words back and see what happened.',
                'Irene sent them back at 04:17 station time.',
                'The reply came eleven minutes later. It was forty-one words long. It was not in English. It was in a language she had never learned, written in an alphabet she did not recognise, and yet she understood every word of it at once, the way you understand a face — all at a glance, none of it because of training.',
                'It said: *We have been waiting a long time for you to answer. It is good to hear your voice again.*',
                'Irene sat very still for a while, and then she did what any good engineer does when a system behaves impossibly: she checked the wiring.',
            ]),
            ('What the Engineers Left', [
                'The wiring was fine. That was the problem.',
                'She went through the whole station inch by inch over the next three days: every cable, every junction, every cold-soldered joint in the maintenance log. She found the first evidence on the second day, behind a panel that had been sealed since the station was built.',
                'There was a message etched into the steel, and it was in her handwriting.',
                'It said the same forty-one words as the console. Below them, in smaller letters, someone — some *her* — had written: *Do not tell Central. They will come and take it apart, and they will not put it back together.*',
                'Irene sat down on the floor of the maintenance corridor and laughed until she cried, and then she got up and went to find a chisel, because if there was one message there would be more.',
            ]),
            ('Eleven Minutes', [
                'By the end of the week she had found nine messages and understood none of them completely.',
                'The patterns were like a language and like a machine at the same time. Some of the etchings were advice. Some were warnings. One was a joke, which upset her more than any of the warnings had, because a joke requires someone to have been here before — someone with her sense of humour, in this station, at some time she could not explain.',
                'On the ninth day the console printed a new message, and this one was short.',
                '*The window closes in eleven minutes. Choose.*',
                'Irene looked at the console. She looked at the sealed panel. She looked at the black square of the viewport, and the great striped face of Jupiter turning slowly beneath her, and the tiny bright dot beyond it that was the sun.',
                'She put her hand on the console, and answered.',
            ]),
        ],
    },
    {
        'title': 'The Quiet Street',
        'author': 'bob',
        'category': _('Mystery'),
        'summary': (
            'Every neighbour remembers a different number of houses on the same '
            'quiet street. One of them is lying.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['whodunit', 'unreliable-narrator'],
        'views': 6240,
        'chapters': [
            ('Number Nine', [
                'There was no number nine, and yet the door was open.',
                'Detective Sergeant Hale had walked Willow Lane a hundred times in her life — to school, from school, past the bakery that became a bookshop that became a phone repair shop. She could have drawn it from memory. She had drawn it from memory, on the back of an envelope, the night the complaint came in.',
                'Seven houses on the left. Eight on the right. No number nine.',
                'But the woman at number eight was standing on her doorstep with a cup of tea and a face full of trouble, and she said the same thing four times in a row: there is a house where there has never been a house, and someone has been living in it.',
                '"How long?" Hale asked.',
                '"Two weeks," the woman said. "Three. I don\'t know. I only noticed when the post came."',
                'The door was open. The hallway was clean. On the hall table there was a letter addressed to Hale, in her own handwriting, with today\'s date.',
            ]),
            ('The Ledger', [
                'The landlord kept two lists. Only one was true.',
                'Hale found them in the back of the bookshop, in a drawer that smelled of pencil shavings and old rain. The first list had eight entries and dated back thirty years. The second had nine, and the ninth had no name, only a date, and the date was yesterday.',
                'She called the council. The council sent a man with a clipboard and a tired face, and the tired man counted the houses three times and said, "Eight. Always been eight."',
                '"And what does your ledger say?"',
                'The tired man went very quiet. "Our ledger says nine," he said. "It\'s been saying nine since 1974. We assumed it was a clerical error."',
                'Hale walked back down the street in the rain, counting doorways. Eight, eight, eight. And then a ninth, with the light on, and somebody inside moving from room to room as if they had all the time in the world.',
            ]),
            ('Last Call', [
                'She knocked. Someone knocked back.',
                'Once, twice, three times — the same rhythm, the same pressure, as if the person on the other side were learning her knock as she went. Hale took her hand off the door and stood very still.',
                '"Police," she said. "Open up."',
                'The knocking stopped. There was a long silence, the sort that has a shape to it, and then footsteps going away down the hall, unhurried, like a person coming home late and taking off their coat.',
                'She tried the handle. It opened.',
                'The house was empty. Not abandoned-empty — lived-in empty. A kettle still warm on the stove. A coat on a hook that was too small for it. In the front room, a chair pulled up to a window that looked out at the street, and on the sill a cup of tea, half drunk, and on the inside of the glass, from the inside, a fingerprint in steam.',
                'Hale looked at the street through the window. Eight houses. And in the reflection, nine.',
            ]),
            ('A Statement', [
                'The statement was three pages long, typed, and signed by Hale herself.',
                'She did not remember giving it. She had gone to the station after the house and asked for a cup of tea and sat down for a minute, and the next thing she knew it was evening and the sergeant on duty was asking whether she wanted a taxi home.',
                'On the last page, in her own words, the statement explained why the ninth house had to be there, and why it would be leaving, and what it had been waiting for all these years.',
                'Hale read it twice. Then she took out her pen and, because a good officer never signs a statement she does not remember giving, she wrote at the bottom: *This is correct, as far as I can tell.*',
                'It was the only honest sentence on the page.',
            ]),
        ],
    },
    {
        'title': 'Emberfall',
        'author': 'carol',
        'category': _('Fantasy'),
        'summary': (
            'In a city built on a sleeping dragon, the guild of fire-keepers '
            'must decide whether to wake it before the winter war begins.'
        ),
        'status': Novel.Status.ONGOING,
        'tags': ['magic-realist', 'found-family'],
        'views': 2710,
        'chapters': [
            ('The City Beneath', [
                'Emberfall was a city of nine terraces, and every one of them was built on the back of something sleeping.',
                'The guild called it the Ember, because that was the polite word, the word you used in front of children and tax collectors. The old word was *drakon*, and nobody used it in the lower terraces, where the stone was warm and the nights never quite got cold.',
                'Tessa had grown up on the third terrace, where the bread rose twice as fast in summer and the cats slept in the street because the flagstones were warm all year. She had learned to read the Ember the way other children learned the tide: a shimmer in the mortar meant a good season, a tremor in the gutters meant a bad one, and a soft orange glow through the cobbles meant the guild would be collecting extra that month.',
                'When she was sixteen she was summoned to the ninth terrace, which was where the guild kept its questions.',
                'They gave her tea in a cup she had to return, and asked her what she could hear.',
                '"Everything," Tessa said.',
            ]),
            ('The Fire Keepers', [
                'The guild of fire-keepers had three rules, and the first was that you never fed the Ember.',
                'The second was that you never lied about what you heard. The third was that if the Ember spoke, you came home immediately and told the High Keeper, even if it was the middle of the night, even if it was raining, even if the thing it said frightened you.',
                'Tessa broke the third rule on her second night.',
                'She was on the fourth terrace, down where the stone was hottest, when she heard the voice for the first time. It was not a voice like a person\'s. It was more like a river turning over in its bed, or a house settling in the cold — something enormous and patient, taking its time to say a single word.',
                'The word was *hungry*.',
                'She did not go home. She stayed out all night with her hand flat against the wall, listening, and by morning she understood two things. The Ember was not asleep. And the guild had been feeding it for two hundred years, one small lie at a time.',
            ]),
            ('The Winter War', [
                'The war came from the north, as wars in that part of the world always did.',
                'It came with three thousand men and forty horses and a banner so old the birds had started nesting in it. It came to the lower terraces first, because the lower terraces had the warmest stone and the fewest walls, and it camped there for a week while its captains argued about what to do next.',
                'Tessa watched them from the third terrace. She was not allowed to watch, but she was very good at not being seen, and she had learned to read the Ember well enough to know that the stone was getting warmer.',
                '"They\'re waking it," she told the High Keeper. "All of them. Every man in that camp is lying about something, and the Ember can hear it."',
                'The High Keeper looked at her for a long time. Then he did something no High Keeper had done in two hundred years.',
                'He asked her what she thought they should do.',
            ]),
            ('What the Stone Said', [
                'The stone said the same thing to everyone who put their hand on it, but nobody liked to admit that.',
                'It said: *I have been listening. I know what you are.* It said it in whatever language you spoke to it in, which was, the guild\'s old books agreed, a sign that it was not saying anything at all — you were simply hearing yourself, caught out.',
                'Tessa put both hands on the stone and did not speak. She listened instead, the way her mother had taught her to listen to bread — not for the words, but for the moment before the words.',
                'The Ember said: *You are not your city.*',
                'She thought about this all through the winter, while the war camped in the lower terraces and the guild argued about the price of feeding, and the cats of Emberfall walked down from the warm streets one by one, as if following somebody.',
            ]),
            ('The Ninth Terrace', [
                'When the Ember woke, it did not burn the city, and the guild was furious.',
                'It rose the way a hill rises: slowly, without any of the drama the old books had promised, until the ninth terrace was no longer a terrace but the top of a shoulder, and the High Keeper was standing on it with his hands open and his robes full of wind.',
                'The war camp was gone. Not vanished — gone the way a bad dream is gone: you look for the thing that frightened you and find only the field, and a few birds, and a small boy who has forgotten what he came for.',
                'Tessa stood on the seventh terrace with the cats, and looked up at the shape against the sky, and understood for the first time that the Ember had never been asleep at all, or feeding, or hungry.',
                'It had been waiting, patiently, for someone to tell it the truth.',
            ]),
        ],
    },
    {
        'title': "The Cartographer's Daughter",
        'author': 'carol',
        'category': _('Historical'),
        'summary': (
            'In 1947, a mapmaker\'s daughter sneaks a forbidden border onto the '
            'official maps of a country that no longer wants to remember.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['cold-war', 'magic-realist'],
        'views': 1980,
        'chapters': [
            ('Lines on Paper', [
                'There are two kinds of border: the kind drawn on maps, and the kind drawn on people.',
                'Anna Voss had grown up between both of them. Her father drew maps for the government office in the old town, and every map he drew had the same line on it: a thin red curve that separated what the office was allowed to admit existed from what it was not.',
                'The red line was wrong. Anna knew it was wrong because she had spent every summer of her childhood on the other side of it, at her grandmother\'s house, which was not on any map but very much existed, with geese in the yard and a lime tree by the fence.',
                'In 1947 the office received a new order: every map was to be redrawn, and the red line was to move two kilometres west.',
                'Her father did not argue. He sat at his desk with his slide rule and his ink, and moved the line. Then he went for a walk he did not return from.',
            ]),
            ('The Forbidden Border', [
                'Anna was nineteen the year she began to steal the maps.',
                'It was not difficult, which was the worst of it. The office had three filing cabinets and one sharp-eyed old woman, and the old woman spent most of her afternoons asleep with a scarf over her face. Anna took one map at a time, brought it home in her coat, copied the missing line onto a fresh sheet with her father\'s pen, and returned the original the next morning.',
                'It took her two months to redraw the entire eastern quarter.',
                'The copies she kept in the linen cupboard, under the sheets, in the place her mother never looked. Once a week she took them out and spread them on the floor and put her finger on her grandmother\'s house and looked at it for a while. It was a strange comfort, being able to see a thing you were not allowed to see.',
                'Then one evening in November the office held an inspection, and the inspector found a map that had two lines on it.',
            ]),
            ('What the Inspector Saw', [
                'The inspector was a man in a grey coat with a face like a closed door.',
                'He held the map up to the window and turned it this way and that, and Anna stood behind her desk and did not breathe. Through the glass the light was going, the old-town warehouses going grey and then blue, and the river doing its slow evening business.',
                '"This line," the inspector said. "Who drew it?"',
                'Anna had an answer prepared. She had had it prepared for two months. She said it now, evenly, in the voice she used for reading out measurements.',
                'The inspector looked at her for a long moment. Then he folded the map along the forbidden line, very carefully, and put it in his coat, and said something Anna did not expect.',
                '"My mother\'s house is on the other side of that line," he said.',
            ]),
            ('A Country That Remembered', [
                'The new maps went to print in the spring, with both lines on them: the official one, in red, and a thin grey one, unremarked in the legend, exactly where Anna and the inspector had put it.',
                'Nobody mentioned the grey line. Nobody had to. People began to write to the office asking whether a road still existed, whether a church was still standing, whether their aunt in the village with the lime tree was still alive. The office answered each letter with the same sentence, which Anna drafted herself: *The enclosed map is correct in every respect.*',
                'Her father came back in the autumn, thinner and quieter, and did not ask about the maps, and Anna did not tell him. She put a copy on his desk instead, and watched him look at it, and watched his face do the thing she had waited a year to see.',
                'It was only a line on paper. But a country is a thing that is remembered more faithfully than it is ruled.',
            ]),
        ],
    },
    {
        'title': 'Neon Rain',
        'author': 'dave',
        'category': _('Urban'),
        'summary': (
            'A night courier in a city that never dries out keeps delivering the '
            'same envelope to the wrong address.'
        ),
        'status': Novel.Status.ONGOING,
        'tags': ['city-life'],
        'views': 1560,
        'chapters': [
            ('Third Delivery', [
                'The city had been raining for eleven days, and the envelope had been in Jin\'s bag for three of them.',
                'That was not his fault. The address was correct, the package was correct, the recipient was home — he had seen the light in the window. The problem was that the recipient was also, in a manner of speaking, himself.',
                'The first time he delivered it, a woman in a yellow coat had signed for it with a pen that didn\'t work and a name that wasn\'t hers.',
                'The second time, the same envelope was back in the queue the next morning, addressed in his own handwriting.',
                'The third time he decided not to deliver it at all.',
            ]),
            ('The Ledger of Rain', [
                'Jin kept a ledger, because he was the sort of person who kept a ledger.',
                'Time, address, weather, the name on the door, the name on the signature line. Eleven days of rain had produced eleven lines, and every one of them ended with a different name and the same yellow coat.',
                'The dispatcher said there was no such woman on the roster. The building\'s doorman said no one had lived at that address for six months. And yet.',
                'On the twelfth day the rain stopped for eleven minutes, and Jin took the envelope, and instead of delivering it, he opened it.',
            ]),
            ('Open Envelope', [
                'Inside was a photograph of the city from above, taken on a bright day none of them had seen in years.',
                'There was a bus stop in it. A bakery. A child on a bicycle. And in the corner, small and unmistakable, a man in a yellow coat standing under an awning, waiting for the rain to stop.',
                'On the back of the photograph somebody had written a date: tomorrow, and an address. Not the address on the envelope. A different one.',
                'Jin put the photograph in his pocket and finished his shift, and for the first time in eleven days he did not mind the rain.',
            ]),
            ('Bright Day', [
                'The address on the back of the photograph turned out to be a teashop that had closed in the spring.',
                'The sign was still up. The chairs were still stacked. But the door was open, and inside, out of the rain, someone had set out two cups and a photograph of the city from above, and was waiting, very patiently, for the light of a bright day to come through the window and fall on the cup marked with his name.',
                'Jin sat down. He did not ask who had set the cups out. In a city that has been raining for eleven days, you do not ask certain questions.',
                'Outside, the rain stopped.',
            ]),
        ],
    },
    {
        'title': 'Coffee Before Sunrise',
        'author': 'dave',
        'category': _('Romance'),
        'summary': (
            'Two night-shift workers keep meeting at the same twenty-four-hour '
            'café at four in the morning, and neither will admit it is on purpose.'
        ),
        'status': Novel.Status.ONGOING,
        'tags': ['slow-burn', 'second-chance', 'tea-shop'],
        'views': 2110,
        'chapters': [
            ('Four in the Morning', [
                'The café on Elston Avenue opened at five, but the back door was never locked, and the night staff had long ago agreed not to notice.',
                'Sofia came in at four, as she did most mornings, and sat at the corner table that was closest to the radiator and furthest from the door. She ordered the same thing every time: black coffee, two sugars, and a slice of whatever hadn\'t sold the day before.',
                'On the morning this story starts, someone was already in the corner.',
                'A nurse, or a doctor, or somebody who had been awake for thirty hours in a uniform that was much too good for the hour. He had a cup of tea and a book he wasn\'t reading, and he looked up when she came in, and then looked down again very quickly.',
                '"That\'s my table," Sofia said.',
                '"It\'s a café," he said. "It\'s a public table."',
                'She sat down opposite him anyway.',
            ]),
            ('Two Sugars', [
                'His name was Daniel. He worked nights at the hospital on the next block. He drank tea with so much milk in it that it was closer to a warm cloud than a drink, and he hated that he had been noticed.',
                'They did not talk about their lives, at first. They talked about the weather, which was easy, and the café, which was easier, and the fact that the corner table was definitely the best table and that both of them knew it, which was not easy at all.',
                'By the second week they had a system. He arrived at three-forty-five and got the corner table. She arrived at four and pretended to be annoyed. He made a great show of giving it up. She made a great show of letting him stay.',
                'By the third week he knew how she took her coffee without asking, and she had started bringing two slices of cake.',
                'Neither of them said the word "again" when they came back the next morning. They did not need to. The thing was already happening, the way morning happens.',
            ]),
            ('Last Shift', [
                'On the last Thursday of the month Daniel didn\'t come in.',
                'Sofia got the corner table at four and drank one black coffee, and then another, and at five she went to work and did not think about it, and at six she thought about it, and at seven she called the hospital.',
                'The nurse on the desk said he had transferred to a ward up north. A promotion, mostly nights still, starts Friday. "He said he left something at the café," the nurse said. "He was going to come back for it."',
                'Sofia went back to the café that evening, though it wasn\'t her shift, and found the thing he had left on the corner table: a book he had never read, with a receipt from the hospital pharmacy used as a bookmark, and on the receipt, in his slightly ridiculous handwriting, the address of the ward up north and one sentence.',
                '*Coffee is at four. You know the table.*',
            ]),
        ],
    },
    {
        'title': 'Orbital Decay',
        'author': 'bob',
        'category': _('Science Fiction'),
        'summary': (
            'The last crew of a dying space station has eleven days of fuel and '
            'one very stubborn reason to stay.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['space-opera', 'ai', 'found-family'],
        'views': 5340,
        'chapters': [
            ('Eleven Days', [
                'The station was called Tern, and it had eleven days left.',
                'This was not a secret. Commander Ito had called the crew into the galley on the first morning of the countdown and written the number on the whiteboard, and to her surprise nobody had argued. They had all done the maths on the flight up. Tern was old, the resupply had been cancelled, and the orbit was decaying the way old things decay: slowly, and then all at once.',
                '"We can take the escape craft on day ten," Ito said. "That gives us nine days to finish the survey and one day to get our things."',
                'The crew looked at each other around the galley table. Then the youngest of them, a hydroponics tech named Sasha, raised a hand.',
                '"What if we don\'t leave on day ten?"',
            ]),
            ('The Stubborn Reason', [
                'The stubborn reason was the seed vault.',
                'Four thousand varieties of rice, wheat, tomato, alfalfa, and a hundred other things nobody had eaten in generations. It was the whole point of Tern, the reason it had been built at all, and it sat in the cold section at the back of the station, quietly doing what seeds do: waiting.',
                'The escape craft could carry seven people. It could carry the vault, too, if you got rid of the seats, the life support, and, presumably, the people.',
                '"There has to be another way," Sasha said.',
                'There was another way. There was always another way. The trick was finding it before the orbit found you.',
            ]),
            ('The Push', [
                'The other way turned out to involve a lot of maths and one very illegal manoeuvre.',
                'Tern had a manoeuvring thruster on its long axis, designed to keep it steady in orbit and used perhaps twice a year. If you fired it for long enough — and nobody had ever fired it for long enough — you could push the station into a higher, slower orbit. The kind that would keep you up there for another eighteen months.',
                'The fuel budget said nine days. The maths said eighteen months. The difference was that eighteen months would leave them with nothing to land with, if they ever wanted to land.',
                'Commander Ito looked at the whiteboard for a long time. Then she crossed out the number eleven and wrote a new number underneath it.',
                '"Okay," she said. "Let\'s do the stupid thing."',
            ]),
            ('Eighteen Months', [
                'The push took three days and nearly killed them twice.',
                'On the first day a coolant line froze in the cold section, and Sasha spent six hours in a suit at minus forty sealing it with tape and prayer. On the third day the manoeuvre overran by four minutes, and the whole station rang like a struck bell, and every loose object in the galley — including the whiteboard — floated slowly up to the ceiling and stayed there.',
                'On the fourth day they all went out to the observation deck, because it was tradition, and looked down at the earth, which had not changed at all.',
                '"Eighteen months," Sasha said.',
                '"Eighteen months," Ito agreed.',
                'Behind them, in the cold section, four thousand varieties of seed went on quietly doing what seeds do: waiting for somebody to come and plant them.',
            ]),
            ('The Message Home', [
                'The first message home reached them on day forty, at the speed of light and with all the warmth the speed of light allows.',
                'It was short. It was from the agency, and it said, in the language agencies use, that the resupply had been reconsidered, and that a ship was on its way, and that they should not, under any circumstances, do anything else stupid.',
                'Ito read it aloud in the galley. When she had finished, nobody said anything for a moment. Then Sasha laughed, and then they all laughed, and then — because they were tired, and because eighteen months is a long time, and because they had done the stupid thing and it had worked — they went out to the observation deck one more time, and watched the sun come up over the rim of the world.',
                'The seeds, in the cold section, went on waiting.',
            ]),
        ],
    },
    {
        'title': 'The Ninth House',
        'author': 'alice',
        'category': _('Mystery'),
        'summary': (
            'A retired astrologer is asked to solve a murder using only the '
            'twelve houses — and one of them is missing from the chart.'
        ),
        'status': Novel.Status.ONGOING,
        'tags': ['whodunit', 'unreliable-narrator'],
        'views': 880,
        'chapters': [
            ('The Chart', [
                'The first thing Mrs Adeyemi noticed about the chart was that it had thirteen houses.',
                'The young detective who had brought it to her had the good grace to look embarrassed. "The computer drew it," he said. "I know there are only twelve. I thought the software was broken."',
                'Mrs Adeyemi turned the paper over and turned it back and held it up to the lamp. Thirteen houses, drawn in a neat mechanical hand, with the angles marked and the planets placed and a thirteenth wedge tucked in where the seventh should have been, or the fourth, depending on which way you read it.',
                '"The software isn\'t broken," she said. "Somebody wanted you to see this."',
                'She had been retired for eleven years, and she had promised herself she would not do this again, and yet here she was, taking out her good pen, because a chart with thirteen houses is not a mistake. It is a confession.',
            ]),
            ('Twelve Doors', [
                'A birth chart is a house with twelve doors, and every door leads to a different room of a person\'s life.',
                'The first house is the self, and the seventh is the other, and the fourth is home, and the tenth is work, and so on around the circle, until you come back to the beginning and find that the house you started in has changed.',
                'The chart on Mrs Adeyemi\'s desk had a thirteenth door, wedged in between the seventh and the eighth, and behind it she could not read anything at all.',
                'She put down her pen. In forty years of reading charts she had never had a door she could not open. It was, she decided, either a very clever forgery or a very frightened client.',
            ]),
            ('The Missing Room', [
                'The client, when she finally met him, was a man in his forties with a face like a well-kept garden.',
                'He did not want his horoscope read. He wanted to know who had drawn the chart. He said he had found it in his late wife\'s desk, along with a letter addressed to him, which he had not opened, and which he had brought with him in a brown envelope with the string wrapped twice around the button.',
                '"Why haven\'t you opened it?" Mrs Adeyemi asked.',
                'The man looked at the envelope for a long time. "Because I\'m afraid it will explain," he said. "And I don\'t think I want the explanation."',
                'Mrs Adeyemi, who had spent her whole life explaining, understood him perfectly, and opened it herself.',
            ]),
        ],
    },
]

# ---------------------------------------------------------------------------
# Multilingual comments.
# Each entry: (novel_title, chapter_index, username, text, reply_to_username, likes, is_spoiler)
# `reply_to_username` set means this is a one-level reply to that user's
# comment on the same chapter. The text is in the commenter's own language on
# purpose — the "Translate" button is the point of mixing them.
# ---------------------------------------------------------------------------
COMMENTS = [
    # The Lantern Keeper
    ('The Lantern Keeper', 0, 'erin', 'That cliffhanger at the end had me reloading the page. Mara is such a well-drawn kid.', None, ['alice', 'dave'], False),
    ('The Lantern Keeper', 0, 'dave', '第一章的節奏很好，期待後面會揭開燈塔的來歷。', None, ['alice'], False),
    ('The Lantern Keeper', 0, 'frank', '灯台の秘密が気になって、続きが待ちきれません。', None, ['alice', 'carol'], False),
    ('The Lantern Keeper', 0, 'carol', 'Финал этой главы просто выбил меня из колеи. Очень красиво написано.', None, ['bob', 'erin'], False),
    ('The Lantern Keeper', 0, 'bob', 'La atmósfera es increíble, casi se puede oler la sal del mar.', None, [], False),
    ('The Lantern Keeper', 0, 'alice', 'Thank you! The sea is going to matter more than you think.', 'erin', [], False),
    ('The Lantern Keeper', 1, 'frank', 'The visitor who is several people at once — that is a terrifying image and I love it.', None, ['alice'], False),
    ('The Lantern Keeper', 1, 'dave', "Le brouillard qui « retient son souffle », c'est magnifique.", None, [], False),
    ('The Lantern Keeper', 2, 'carol', 'The arrangement line gave me chills. This is going somewhere wonderful.', None, ['alice', 'frank'], False),
    ('The Lantern Keeper', 4, 'erin', '最後那句「霧裡滿是燈光」太有畫面了，等不及想看下一章！', None, ['alice'], False),
    ('The Lantern Keeper', 4, 'frank', '안개 속의 불빛이라는 마지막 문장이 너무 좋아요.', None, [], False),
    # Signal from Ganymede
    ('Signal from Ganymede', 0, 'frank', 'As someone who works in this field: the eleven-minute interval is a lovely touch. It is exactly the kind of number a real engineer would obsess over.', None, ['alice', 'bob'], False),
    ('Signal from Ganymede', 0, 'bob', 'Un semnal semnat cu propriul nume — genial. Este un început superb.', None, [], False),
    ('Signal from Ganymede', 1, 'carol', '自分宛のメッセージが自分の筆跡で届くなんて、ぞっとしました。', None, ['alice'], False),
    ('Signal from Ganymede', 2, 'erin', 'Момент со словами «проверила проводку» — это очень по-настоящему.', None, [], False),
    # The Quiet Street
    ('The Quiet Street', 0, 'frank', 'A house that exists only for some people. This is my kind of mystery.', None, ['bob'], False),
    ('The Quiet Street', 0, 'erin', '門牌號碼那種矛盾感很毛骨悚然，作者很會營造氣氛。', None, [], False),
    ('The Quiet Street', 1, 'dave', 'Zwei Listen, von denen nur eine wahr ist — das ist ein großartiger Satz.', None, ['bob'], False),
    ('The Quiet Street', 3, 'carol', 'This spoiler-free comment: the ending is worth the whole book.', None, ['bob', 'alice', 'frank'], False),
    ('The Quiet Street', 3, 'frank', 'Spoiler warning — the fingerprint in the steam is the clue that ties everything together.', None, [], True),
    # Emberfall
    ('Emberfall', 0, 'dave', 'A city where the bread rises twice as fast because the ground is warm. This is worldbuilding.', None, ['carol', 'erin'], False),
    ('Emberfall', 1, 'erin', 'エンバーが「お腹が空いた」と囁く場面、息を止めて読みました。', None, [], False),
    ('Emberfall', 3, 'frank', '«Ты — это не твой город» — вот это поворот.', None, ['carol'], False),
    # The Cartographer's Daughter
    ("The Cartographer's Daughter", 0, 'frank', 'The opening line about two kinds of border is going into my margins.', None, ['carol', 'bob'], False),
    ("The Cartographer's Daughter", 2, 'erin', '審查官說「我母親的家就在那條線的另一邊」時，我真的倒抽一口氣。', None, ['carol'], False),
    ("The Cartographer's Daughter", 3, 'bob', 'A quiet, perfect ending. More historical fiction like this, please.', None, ['carol'], False),
    # Neon Rain
    ('Neon Rain', 0, 'carol', '十一日間の雨と、同じ封筒。街の質感がすごく良いです。', None, ['dave'], False),
    ('Neon Rain', 2, 'erin', 'The photograph of the bright day is the best image in the whole story.', None, [], False),
    # Coffee Before Sunrise
    ('Coffee Before Sunrise', 0, 'erin', 'I am the corner-table person. I see myself in this and I am not entirely comfortable.', None, ['dave', 'carol'], False),
    ('Coffee Before Sunrise', 1, 'carol', '「早晨就是這樣發生的」這一句，溫柔得剛剛好。', None, ['dave'], False),
    ('Coffee Before Sunrise', 2, 'frank', 'The receipt as a bookmark is such a small, human detail.', None, ['dave'], False),
    # Orbital Decay
    ('Orbital Decay', 0, 'carol', '«Одиннадцать дней» на белой доске — и сразу всё понятно про команду.', None, ['bob'], False),
    ('Orbital Decay', 2, 'dave', "Let's do the stupid thing. Best commander line in recent memory.", None, ['bob', 'frank'], False),
    ('Orbital Decay', 3, 'erin', '十八か月、という数字がとても好きです。希望の重さがある。', None, [], False),
    # The Ninth House
    ('The Ninth House', 0, 'frank', 'A chart with thirteen houses. My brain did a little flip.', None, ['alice'], False),
    ('The Ninth House', 1, 'bob', 'Mrs Adeyemi is the detective we deserve.', None, ['alice', 'erin'], False),
]

# A deleted comment, to show the soft-delete state on the reader page.
DELETED_COMMENT = {
    'username': 'frank',
    'chapter': ('The Lantern Keeper', 0),
    'text': 'This was a duplicate post, sorry!',
}

# Threaded discussion board posts.
DISCUSSIONS = [
    {
        'user': 'frank',
        'title': 'What are you reading this month?',
        'body': 'Looking for recommendations. I mostly read science fiction, but I am trying to branch out.',
        'novel': None,
        'replies': [
            ('erin', 'Try *Coffee Before Sunrise* if you want something gentle. *Emberfall* if you want something big.', None, ['frank']),
            ('alice', 'Thank you for the kind words, Erin!', 'erin', []),
            ('carol', 'If you have not read *The Quiet Street*, start there. It is short and it will ruin your afternoon in the best way.', None, ['frank', 'bob']),
        ],
    },
    {
        'user': 'carol',
        'title': 'Discussion: how much worldbuilding is too much?',
        'body': 'I keep writing entire histories for cities that appear for one paragraph. Is that a problem, or is it just how some of us work?',
        'novel': 'Emberfall',
        'replies': [
            ('alice', 'I think it is only a problem if the reader can tell. If it is in the walls, keep it.', None, ['carol']),
            ('dave', 'My rule: if a background detail does not change how a character walks down a street, it goes in a notes file, not the chapter.', None, ['carol', 'frank']),
            ('carol', 'That is a much more disciplined rule than mine, Dave. Noted.', 'dave', []),
        ],
    },
    {
        'user': 'bob',
        'title': 'Spoilers: The Quiet Street ending — what did you notice?',
        'body': 'I finished it last night. There is one detail in chapter four I cannot stop thinking about. What did everyone else spot?',
        'novel': 'The Quiet Street',
        'replies': [
            ('erin', 'The reflection in the window. That is all I will say.', None, ['bob']),
            ('frank', 'And the letter with the date on it. That broke me a little.', None, []),
        ],
    },
    {
        'user': 'erin',
        'title': 'Weekly reading thread',
        'body': 'Post what you are reading, what you finished, and what you dropped. No judgement.',
        'novel': None,
        'replies': [
            ('dave', 'Finished *Orbital Decay*. Cried on a bus. Ten out of ten.', None, ['erin']),
            ('carol', 'Reading *Signal from Ganymede* and taking notes. Twelve pages of notes so far.', None, []),
            ('alice', 'Thank you both!', None, []),
        ],
    },
    {
        'user': 'alice',
        'title': 'Questions about the Inkwell editor',
        'body': 'Anyone know if there is a way to reorder chapters without opening each one? Asking for a friend who definitely is not me.',
        'novel': None,
        'replies': [
            ('bob', 'Move up / Move down on the novel page. It is hidden in the chapter list but it works.', None, ['alice']),
        ],
    },
]

# Discussion replies / comments that should produce an unread notification in
# someone's bell (recipient is the parent author or the novel author).
# (recipient_username, kind, message, url)
NOTIFICATIONS = [
    ('alice', Notification.Kind.REPLY, 'Erin replied to your comment on The Lantern Keeper.', ''),
    ('alice', Notification.Kind.NEW_CHAPTER, 'Dave is reading The Lantern Keeper.', ''),
    ('bob', Notification.Kind.REPLY, 'Frank replied in "Spoilers: The Quiet Street ending".', ''),
]

# Reports in the moderation queue.
REPORTS = [
    ('erin', 'comment', 'Spoiler posted without a warning on a chapter that has none.'),
    ('frank', 'novel', 'The summary contains a plot point from the final chapter.'),
]

RATINGS = {
    'The Lantern Keeper': {'erin': 5, 'dave': 4, 'frank': 5, 'bob': 4},
    'Signal from Ganymede': {'frank': 5, 'carol': 4, 'bob': 3},
    'The Quiet Street': {'frank': 5, 'erin': 4, 'dave': 5, 'carol': 3, 'alice': 4},
    'Emberfall': {'dave': 5, 'erin': 4, 'frank': 4},
    "The Cartographer's Daughter": {'frank': 5, 'erin': 5, 'bob': 4},
    'Neon Rain': {'carol': 4, 'erin': 3},
    'Coffee Before Sunrise': {'erin': 5, 'carol': 4, 'frank': 3},
    'Orbital Decay': {'carol': 5, 'dave': 4, 'erin': 4, 'frank': 5},
    'The Ninth House': {'frank': 4, 'bob': 4},
}

FAVORITES = {
    'The Lantern Keeper': ['erin', 'dave', 'frank', 'carol'],
    'Signal from Ganymede': ['frank', 'carol'],
    'The Quiet Street': ['frank', 'erin', 'dave', 'alice', 'carol'],
    'Emberfall': ['dave', 'erin', 'frank', 'bob'],
    "The Cartographer's Daughter": ['frank', 'erin', 'bob', 'alice'],
    'Neon Rain': ['carol', 'erin'],
    'Coffee Before Sunrise': ['erin', 'carol', 'frank', 'alice'],
    'Orbital Decay': ['carol', 'dave', 'erin', 'frank', 'bob'],
    'The Ninth House': ['frank', 'bob', 'erin'],
}

# follower -> authors they follow
FOLLOWS = {
    'erin': ['alice', 'dave', 'carol'],
    'dave': ['alice', 'carol'],
    'frank': ['alice', 'bob'],
    'carol': ['alice', 'bob', 'dave'],
    'bob': ['carol'],
    'alice': ['erin'],
}

# reader -> [(title, chapter_index)] last-read positions
READING_PROGRESS = {
    'erin': [('The Lantern Keeper', 2), ('Coffee Before Sunrise', 1), ('The Quiet Street', 3)],
    'dave': [('The Lantern Keeper', 1), ('Emberfall', 0)],
    'frank': [('Signal from Ganymede', 1), ('Orbital Decay', 2)],
    'carol': [('The Ninth House', 0)],
    'bob': [('Coffee Before Sunrise', 0)],
}

OUTLINES = {
    'The Lantern Keeper': [
        ('Who is the girl?', 'She is the keeper who stayed. Reveal her name in chapter 6.'),
        ('The debt', 'The sea always takes what it is owed — decide what the debt actually is.'),
        ('Ending', 'Mara keeps the light. The girl leaves. The sea forgets for a while.'),
    ],
    'Signal from Ganymede': [
        ('The other Irene', 'She is from a station that was never built. Or is she?'),
        ('The window', 'Eleven minutes is not time, it is a countdown to a choice.'),
    ],
    'The Quiet Street': [
        ('The ninth house', 'It is not haunted. It is *remembered* into being by whoever needs it.'),
        ('Hale', 'She has been to the house before, as a child, and forgot.'),
    ],
    'Emberfall': [
        ('Guild rules', 'Three rules, and Tessa breaks the third on night two.'),
        ('The war', 'It is a lie the Ember is listening to, not a real army.'),
    ],
    "The Cartographer's Daughter": [
        ('Two kinds of border', 'The whole book in one line. Keep it as the epigraph.'),
        ('The inspector', 'He is not the villain. He is the other half of the map.'),
    ],
}


class Command(BaseCommand):
    help = 'Populate the database with realistic demo categories, users, novels and interactions.'

    @transaction.atomic
    def handle(self, *args, **options):
        rng = random.Random(3383)  # deterministic likes / view noise
        self._seed_categories_and_tags()
        users = self._seed_users()
        novels = self._seed_novels(users, rng)
        self._seed_comments(users, novels)
        self._seed_ratings_and_favorites(users, novels)
        self._seed_social(users, novels)
        self._seed_discussions(users, novels)
        self._seed_outlines(novels)
        self._seed_notifications(users, novels)
        self._seed_reports(users, novels)

        self.stdout.write(self.style.SUCCESS(
            'Demo data ready: %d novels, %d chapters, %d comments, %d discussions.'
            % (
                Novel.objects.count(),
                Chapter.objects.count(),
                Comment.objects.count(),
                Discussion.objects.count(),
            )
        ))

    # -- helpers ------------------------------------------------------------

    def _seed_categories_and_tags(self):
        for name in CATEGORIES:
            Category.objects.get_or_create(name=name)
        for name in TAGS:
            Tag.objects.get_or_create(name=name)

    def _seed_users(self):
        admin, created = User.objects.get_or_create(
            username=ADMIN,
            defaults={
                'is_staff': True,
                'is_superuser': True,
                'email': 'admin@example.com',
                'first_name': 'Site',
                'last_name': 'Admin',
            },
        )
        if created:
            admin.set_password(ADMIN_PASSWORD)
            admin.save()
            self.stdout.write('Created admin (password: %s)' % ADMIN_PASSWORD)

        users = {}
        for username, (nickname, bio) in USERS.items():
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(DEMO_PASSWORD)
                user.email = '%s@example.com' % username
                user.save()
                # A couple of followers looks more lived-in than zero.
                user.profile.nickname = nickname
                user.profile.bio = bio
                user.profile.email_verified = True
                user.profile.save()
                self.stdout.write('Created user: %s (password: %s)' % (username, DEMO_PASSWORD))
            users[username] = user
        return users

    def _seed_novels(self, users, rng):
        novels = {}
        now = timezone.now()
        # Stagger creation/update so the "recent" and "newest" sorts differ.
        for index, data in enumerate(NOVELS):
            author = users[data['author']]
            category = Category.objects.get(name=data['category'])
            novel, created = Novel.objects.get_or_create(
                title=data['title'],
                author=author,
                defaults={
                    'category': category,
                    'summary': data['summary'],
                    'status': data['status'],
                    'view_count': data['views'],
                },
            )
            if not created:
                # Already there (e.g. an older seed run): top up missing
                # chapters so comments that reference a later chapter still
                # have a place to live. Existing user edits are left alone.
                existing_titles = set(novel.chapters.values_list('title', flat=True))
                for title, paragraphs in data['chapters']:
                    if title in existing_titles:
                        continue
                    NovelService.create_chapter(
                        novel, title=title, content='\n\n'.join(paragraphs))
                novels[data['title']] = novel
                continue

            novel.tags.set(Tag.objects.filter(name__in=data['tags']))
            for chapter_index, (title, paragraphs) in enumerate(data['chapters']):
                content = '\n\n'.join(paragraphs)
                # Older novels got their chapters earlier.
                published = now - timedelta(days=len(NOVELS) - index - 1, hours=chapter_index)
                NovelService.create_chapter(
                    novel, title=title, content=content, published_at=published)
            NovelService.publish(novel)
            # Each novel gets its own "last updated" slot so ordering is stable.
            chapter_count = len(data['chapters'])
            Novel.objects.filter(pk=novel.pk).update(
                word_count=sum(c.word_count for c in novel.chapters.all()),
                created_at=now - timedelta(days=len(NOVELS) - index + 3),
                updated_at=now - timedelta(hours=index * 6 + 1),
            )
            novels[data['title']] = novel
            self.stdout.write('Created novel: %s (%d chapters)' % (novel.title, chapter_count))
        return novels

    def _seed_comments(self, users, novels):
        # First pass: top-level comments, keyed by (title, chapter, username).
        top = {}
        for title, chapter_index, username, text, reply_to, likes, spoiler in COMMENTS:
            if reply_to:
                continue
            novel = novels[title]
            chapter = self._chapter_at(novel, chapter_index)
            if chapter is None:
                continue
            comment, _ = Comment.objects.get_or_create(
                user=users[username],
                chapter=chapter,
                parent=None,
                content=text,
                defaults={'is_spoiler': spoiler},
            )
            if likes:
                comment.likes.add(*[users[name] for name in likes if name in users])
            top[(title, chapter_index, username)] = comment

        # Second pass: one-level replies point at the parent's top-level comment.
        for title, chapter_index, username, text, reply_to, likes, _spoiler in COMMENTS:
            if not reply_to:
                continue
            parent = top.get((title, chapter_index, reply_to))
            if parent is None:
                continue
            novel = novels[title]
            chapter = self._chapter_at(novel, chapter_index)
            if chapter is None:
                continue
            reply, _ = Comment.objects.get_or_create(
                user=users[username],
                chapter=chapter,
                parent=parent,
                content=text,
            )
            if likes:
                reply.likes.add(*[users[name] for name in likes if name in users])

        # One soft-deleted comment, so the reader page has a hidden row.
        title, chapter_index = DELETED_COMMENT['chapter']
        novel = novels[title]
        chapter = self._chapter_at(novel, chapter_index)
        if chapter is not None:
            deleted, created = Comment.objects.get_or_create(
                user=users[DELETED_COMMENT['username']],
                chapter=chapter,
                parent=None,
                content=DELETED_COMMENT['text'],
            )
            if created:
                deleted.is_active = False
                deleted.save(update_fields=['is_active'])

    def _seed_ratings_and_favorites(self, users, novels):
        for title, scores in RATINGS.items():
            novel = novels[title]
            for username, score in scores.items():
                Rating.objects.get_or_create(
                    user=users[username], novel=novel, defaults={'score': score})
        for title, usernames in FAVORITES.items():
            novel = novels[title]
            for username in usernames:
                Favorite.objects.get_or_create(user=users[username], novel=novel)

    def _seed_social(self, users, novels):
        for follower, authors in FOLLOWS.items():
            for author in authors:
                Follow.objects.get_or_create(
                    follower=users[follower], author=users[author])
        for username, positions in READING_PROGRESS.items():
            for title, chapter_index in positions:
                novel = novels[title]
                chapter = self._chapter_at(novel, chapter_index)
                if chapter is None:
                    continue
                ReadingProgress.objects.update_or_create(
                    user=users[username], novel=novel,
                    defaults={'chapter': chapter},
                )

    @staticmethod
    def _chapter_at(novel, chapter_index):
        """Return the n-th chapter by order, or None when the novel is shorter."""
        chapter = novel.chapters.order_by('order')[chapter_index:chapter_index + 1].first()
        return chapter

    def _seed_discussions(self, users, novels):
        for data in DISCUSSIONS:
            discussion, created = Discussion.objects.get_or_create(
                user=users[data['user']],
                title=data['title'],
                defaults={
                    'body': data['body'],
                    'novel': novels.get(data['novel']) if data['novel'] else None,
                },
            )
            if not created:
                continue
            reply_objs = {}
            for username, text, parent_key, likes in data['replies']:
                parent = reply_objs.get(parent_key)
                reply, _ = DiscussionReply.objects.get_or_create(
                    discussion=discussion, user=users[username],
                    parent=parent, content=text,
                )
                if likes:
                    reply.likes.add(*[users[name] for name in likes if name in users])
                reply_objs[username] = reply

    def _seed_outlines(self, novels):
        for title, items in OUTLINES.items():
            novel = novels[title]
            for order, (item_title, body) in enumerate(items, start=1):
                OutlineItem.objects.get_or_create(
                    novel=novel, title=item_title,
                    defaults={'body': body, 'order': order},
                )

    def _seed_notifications(self, users, novels):
        for username, kind, message, url in NOTIFICATIONS:
            Notification.objects.get_or_create(
                recipient=users[username], kind=kind, message=message,
                defaults={'url': url},
            )

    def _seed_reports(self, users, novels):
        novel = novels['The Quiet Street']
        comment = Comment.objects.filter(
            chapter__novel=novel, is_spoiler=True).first()
        for username, target, reason in REPORTS:
            reporter = users[username]
            if target == 'comment':
                Report.objects.get_or_create(
                    reporter=reporter, comment=comment, reason=reason)
            else:
                Report.objects.get_or_create(
                    reporter=reporter, novel=novel, reason=reason)
