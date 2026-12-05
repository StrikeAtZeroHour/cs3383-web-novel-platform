"""Seed the database with realistic demo data.

Usage:
    python manage.py seed_demo

Idempotent: safe to run repeatedly. Creates categories, tags, an admin and six
demo users, nine published novels (real, well-known English short works, each
retold here as an original reading-guide in several chapters), favorites,
ratings, comments in many languages, a discussion board, follows, reading
progress, outline items, notifications and reports.

The novels are real, existing books by their real authors; only the *titles,
authors, publication years and real plot summaries* are factual. The chapter
text below is original reading-guide prose written for this demo (it is **not**
copied from the source works, which remain in copyright or are public domain),
so the reader page shows sensible prose without reproducing protected text.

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
    'classic', 'allegory', 'dystopia', 'gothic', 'adventure', 'coming-of-age',
    'science-fiction', 'satire', 'short-read', 'public-domain', 'american',
    'english',
]

# ---------------------------------------------------------------------------
# Users: password is the same demo password for everyone except admin.
# ---------------------------------------------------------------------------
ADMIN = 'admin'
ADMIN_PASSWORD = 'admin12345'
DEMO_PASSWORD = 'demo12345'

USERS = {
    # username: (nickname, bio)
    'alice': ('Alice Chen', 'Reads the classics in three languages. Here for Gatsby and Orwell.'),
    'bob': ('Bob Lindqvist', 'Mystery and gothic reader. Give me a haunted house and a locked room.'),
    'carol': ('Carol Okafor', 'Literary historian. Shelley, Wells, and the birth of science fiction.'),
    'dave': ('Dave Rivera', 'Reads short, honest books about ordinary people. Steinbeck is the patron.'),
    'erin': ('Erin Sullivan', 'Reader first, writer second. Fell in love with books through Animal Farm.'),
    'frank': ('Frank Nakamura', 'Scientists, islands, and the sea between them. Hemingway and Golding.'),
}

# ---------------------------------------------------------------------------
# Novels. Each chapter is (title, [paragraphs]); paragraphs are joined by a
# blank line on save. The titles, authors, years and summaries are factual;
# the chapter text is an original reading guide (not copied from the source).
# `real_author` is shown at the top of the summary.
# ---------------------------------------------------------------------------
NOVELS = [
    {
        'title': 'The Great Gatsby',
        'real_author': 'F. Scott Fitzgerald (1925)',
        'author': 'alice',
        'category': _('Historical'),
        'summary': (
            'A reading of The Great Gatsby by F. Scott Fitzgerald (1925). On '
            'Long Island in the summer of 1922, a mysterious millionaire named '
            'Jay Gatsby throws lavish parties to win back Daisy Buchanan, the '
            'woman he loved and lost. Narrated by Daisy\'s cousin Nick Carraway, '
            'the story becomes a portrait of the American Dream gone hollow.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'american', 'public-domain', 'coming-of-age'],
        'views': 6240,
        'chapters': [
            ('Chapter 1 — Nick and the Eggs', [
                'The summer of 1922 begins with a move. Nick Carraway, a young '
                'bond salesman from the Midwest, rents a small house on West Egg, '
                'the less fashionable of the two Long Island villages that face '
                'each other across a bay.',
                'Across the water sits East Egg, home of old money and of his '
                'cousin Daisy Buchanan and her husband Tom, a former football '
                'star with a temper and a secret. In the first evening the reader '
                'sees everything that will matter: the green light at the end of '
                'Daisy\'s dock, and the enormous mansion next door whose owner '
                'nobody seems to know.',
            ]),
            ('Chapter 2 — The Valley of Ashes', [
                'Between West Egg and the city lies a stretch of grey waste the '
                'book calls the valley of ashes, watched over by the fading eyes '
                'of a billboard.',
                'Here Tom takes Nick on a detour to meet Myrtle Wilson, the wife '
                'of a garage owner, with whom Tom is having an affair. The scene '
                'is a descent: from light to dust, from the polished dinner table '
                'to a cramped apartment and a party that is not a celebration '
                'but an escape.',
            ]),
            ('Chapter 3 — The Party', [
                'Nick finally meets his neighbour when an invitation, untypically '
                'formal, arrives at his door.',
                'Gatsby\'s parties are loud, enormous and strangely impersonal. '
                'Guests arrive without knowing their host, and rumours replace '
                'fact: the man is a bootlegger, a spy, a murderer. When Nick does '
                'meet Gatsby, the answer surprises him. The party is a performance '
                'aimed at a single absent guest, and the green light is the only '
                'thing Gatsby truly looks at.',
            ]),
            ('Chapter 4 — The Rumour of Gatsby', [
                'On a drive into the city, Gatsby offers Nick a version of his own '
                'life that sounds like a story from a magazine.',
                'He was educated at Oxford, he inherited a fortune, he crossed the '
                'ocean in wartime and was decorated. A photograph, produced with '
                'perfect timing, seems to prove the first claim. Nick is '
                'fascinated and suspicious in equal measure. The novel makes the '
                'reader ask where biography ends and invention begins.',
            ]),
            ('Chapter 5 — Tea at Nick\'s', [
                'Gatsby asks Nick for a favour: to invite Daisy to tea so that she '
                'might, by accident, meet him again.',
                'The reunion is the emotional centre of the book. Gatsby, who '
                'seemed so calm at his own parties, is almost undone by nerves. '
                'The clock on Nick\'s mantelpiece becomes a small symbol, a token '
                'of time the characters cannot put back. The dream, once merely '
                'desired, is suddenly real enough to be lost.',
            ]),
            ('Chapter 6 — The Reality of the Dream', [
                'Tom Buchanan, as guests at one of Gatsby\'s parties, finally sees '
                'the man for what he is and dislikes him at once.',
                'The facts of Gatsby\'s background emerge: not inherited wealth but '
                'a self invented on the blank page of a boyhood ambition, under '
                'the name James Gatz. Nick realises that Gatsby\'s dream is as '
                'impossible as it is sincere. Daisy does not exist in the present, '
                'only in the moment Gatsby refuses to let go of.',
            ]),
            ('Chapter 7 — The Plaza', [
                'The hottest day of the summer forces everything into the open.',
                'At the Plaza hotel, in a suite borrowed for an argument, Gatsby '
                'demands that Daisy say she never loved Tom. She cannot say it '
                'cleanly, and the dream cracks along a seam that was always there. '
                'Driving home, Daisy is at the wheel when Myrtle Wilson is struck '
                'and killed. Gatsby resolves to protect her, and the novel turns '
                'toward its cold ending.',
            ]),
            ('Chapter 8 — The Last Night', [
                'Nick spends the last night awake, listening to Gatsby\'s story '
                'come apart.',
                'Gatsby finally tells the truth about Daisy and the years he spent '
                'waiting for her, and Nick understands the whole shape of the '
                'man\'s life: a waiting that was itself the point. In the morning, '
                'a shot is heard from the mansion. The green light has gone out, '
                'and the reader is left with the feeling that something beautiful '
                'and wrong has ended.',
            ]),
            ('Chapter 9 — The End of the Party', [
                'Almost nobody comes to the funeral.',
                'Nick arranges what little there is: a farewell attended by a '
                'handful of people, most of whom barely knew the dead man. Old '
                'money retreats, the parties stop, the long empty season begins. '
                'The final line sums up the book: we beat on, boats against the '
                'current, borne back ceaselessly into the past.',
            ]),
        ],
    },
    {
        'title': 'Animal Farm',
        'real_author': 'George Orwell (1945)',
        'author': 'erin',
        'category': _('Fantasy'),
        'summary': (
            'A reading of Animal Farm by George Orwell (1945). A farmyard fable '
            'in which the animals overthrow their human owner and build an equal '
            'society, only to see a new tyranny rise in the name of the revolution. '
            'It is a satire of totalitarianism told in a tone so plain that the '
            'horror arrives quietly.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'allegory', 'dystopia', 'satire'],
        'views': 5980,
        'chapters': [
            ('Chapter 1 — The Dream', [
                'Old Major, the prize boar, calls the animals of Manor Farm '
                'together to share a dream.',
                'Humans, he argues, take the fruits of the animals\' labour and '
                'give nothing back. His vision is simple and stirring: a world '
                'without men, where produce belongs to those who make it. His '
                'death days later leaves the vision without an owner, and a '
                'vision without an owner is dangerous to whichever side grabs it.',
            ]),
            ('Chapter 2 — The Rebellion', [
                'The pigs take charge of organising the others, teaching '
                'themselves to read and write.',
                'When the farmer forgets to feed the animals, a small rebellion '
                'becomes a seizure of the whole farm. The pigs rename it Animal '
                'Farm and paint seven commandments on the barn wall, the first '
                'being that all animals are equal. Snowball and Napoleon, the two '
                'leading pigs, are already dividing the work of power between them.',
            ]),
            ('Chapter 3 — Harvest and Rules', [
                'The first harvest is a success, and the animals are proud of the '
                'work they now do for themselves.',
                'The pigs take the supervisory role, eating the milk and the windfall '
                'apples and claiming the leadership needs them. Already the '
                'commandments have begun to bend toward the pigs\' interests. The '
                'reader notices what the animals, loyal to the cause, do not.',
            ]),
            ('Chapter 4 — The Neighbours', [
                'Word of the rebellion spreads, and the neighbouring farmers grow '
                'alarmed.',
                'The animals defend the farm in a first battle, and the pigs '
                'celebrate their own bravery. Snowball earns a reputation for '
                'strategy; Napoleon earns a reputation for being everywhere and '
                'claiming everything. The outside world has now given the farm a '
                'permanent enemy, and enemies are useful to leaders.',
            ]),
            ('Chapter 5 — Windmill and Purge', [
                'Snowball proposes building a windmill to make life easier; '
                'Napoleon answers with force.',
                'The dogs, raised in secret, drive Snowball off the farm, and '
                'Napoleon consolidates power alone. In the same breath he adopts '
                'the windmill as his own idea and blames Snowball for every problem '
                'since the rebellion. The satirical engine of the novel is now '
                'running: yesterday\'s leader becomes today\'s villain.',
            ]),
            ('Chapter 6 — The Windmill Falls', [
                'The animals rebuild the windmill after a storm, and the pigs '
                'explain the storm as sabotage.',
                'Exhaustion deepens and the food they earn is rationed. The pigs '
                'begin to sleep in beds and trade in the name of the farm. Every '
                'step away from the founding dream is announced as a sacrifice '
                'necessary for the dream\'s survival.',
            ]),
            ('Chapter 7 — The Confessions', [
                'The pigs demand confessions from animals who allegedly plotted '
                'with Snowball, and the dogs carry out the executions.',
                'Then, in one of the most unsettling scenes in English fiction, the '
                'animals see the commandment about killing changed from never to '
                'somehow. The ruling class rewrites history by editing the wall. '
                'The sheep bleat whatever slogan they are taught.',
            ]),
            ('Chapter 8 — The Battle', [
                'The men attack again; with great losses the animals drive them '
                'off.',
                'Napoleon has arranged the defence from a distance and is credited '
                'with heroism. A second windmill is built and then blown up. The '
                'pigs take to drink, and the commandment about drink is quietly '
                'revised to forbid excess rather than forbidden entirely.',
            ]),
            ('Chapter 9 — The Schoolhouse', [
                'A schoolhouse is built for the pigs, while the working animals are '
                'worked harder than before the rebellion.',
                'Old Boxer, the loyal horse, collapses from overwork and is sold to '
                'the slaughterhouse; the pigs use the money for whisky. The '
                'reader is meant to feel the betrayal as sharply as the animals '
                'do, and to see how the wall of rhetoric hides the fact of it.',
            ]),
            ('Chapter 10 — The Final Commandment', [
                'Years pass, and the pigs walk on two legs in tailored clothes.',
                'The last commandment changes: all animals are equal, but some are '
                'more equal than others. At a dinner with the neighbouring farmers, '
                'the pigs announce they are now allied with men and that the '
                'revolution is finished. The animals look from pig to man and back, '
                'and can no longer tell the difference.',
            ]),
        ],
    },
    {
        'title': 'Of Mice and Men',
        'real_author': 'John Steinbeck (1937)',
        'author': 'dave',
        'category': _('Historical'),
        'summary': (
            'A reading of Of Mice and Men by John Steinbeck (1937). During the '
            'Great Depression, two migrant workers travel together in search of '
            'work: George, sharp and weary, and Lennie, strong and gentle-minded. '
            'Their dream of a small farm of their own seems close enough to touch, '
            'until it does not.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'american', 'coming-of-age'],
        'views': 4870,
        'chapters': [
            ('Chapter 1 — By the River', [
                'Two men camp by the Salinas River the night before reporting to '
                'work.',
                'George warns Lennie to keep away from the new boss and from the '
                'trouble that always seems to find him. They rehearse the old '
                'dream: a few acres, rabbits, a place where nobody tells them to '
                'move on. The tenderness between them is the whole point of the '
                'book, and so is the fragility of the plan.',
            ]),
            ('Chapter 2 — The Ranch', [
                'At the ranch the men meet the boss, his son Curley, and Curley\'s '
                'lonely wife.',
                '"Waitin\' for a girl to show up," the men say of her, and nobody '
                'means it kindly. George senses danger at once, because Curley is '
                'small and angry and looking for a fight, and Lennie is a large, '
                'careful man who does not understand how strength can be a trap.',
            ]),
            ('Chapter 3 — The Dream Named Aloud', [
                'In the bunkhouse, the dream is spoken aloud for the first time in '
                'front of another person.',
                'An old worker named Candy hears it and offers his savings to join '
                'them. For a moment the farm becomes real enough to nearly '
                'buy. Curley starts a fight with Lennie, and Lennie crushes his '
                'hand without meaning to. The danger has moved from the abstract '
                'into the open.',
            ]),
            ('Chapter 4 — Saturday Night', [
                'Most of the men go to town, and the bunkhouse empties.',
                'Lennie and Candy are left behind with the crooks, the black '
                'stable buck, and then Curley\'s wife comes in. The scene is about '
                'isolation: each person in the room is lonely and none of them can '
                'say it. Little is decided, but much is revealed about who has '
                'power and who has no one.',
            ]),
            ('Chapter 5 — The Barn', [
                'In the barn, alone, Lennie accidentally kills the wife\'s puppy, '
                'and then, in fear, something worse.',
                'The pause after it is the hardest part of the novel. The reader '
                'knows what George will have to decide, and so does George. '
                'Lennie, who only wanted something soft to pet, has crossed a '
                'line the others will not forgive.',
            ]),
            ('Chapter 6 — By the River Again', [
                'When the other men go after Lennie with a gun, George goes too, '
                'and finds him by the river where the story began.',
                'He takes the dream and tells it once more, softly, for the last '
                'time. Then he does the merciful and unbearable thing, and the '
                'ranch, the rabbits, the small farm that would have belonged to '
                'them, all vanish with a single shot.',
            ]),
        ],
    },
    {
        'title': 'The Old Man and the Sea',
        'real_author': 'Ernest Hemingway (1952)',
        'author': 'frank',
        'category': _('Urban'),
        'summary': (
            'A reading of The Old Man and the Sea by Ernest Hemingway (1952). '
            'Santiago, an old Cuban fisherman, has gone eighty-four days without '
            'a catch. He sails far out and hooks a gigantic marlin, and the '
            'novella follows the long struggle between man, fish and the sea — a '
            'parable about endurance and dignity.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'adventure', 'coming-of-age'],
        'views': 4120,
        'chapters': [
            ('Part 1 — Eighty-Four Days', [
                'Santiago is an old man who has gone eighty-four days without a '
                'fish, and the parents of his young friend Manolin have forbidden '
                'the boy to sail with him.',
                'The old man, undaunted, keeps out the line with a patience that '
                'is almost a faith. The boy still visits him, buys him sardines '
                'and talks about the great baseball player, and the two of them '
                'carry on a ritual of respect that the village\'s pity cannot erase.',
            ]),
            ('Part 2 — Out Beyond the Others', [
                'On the eighty-fifth day Santiago sails far beyond the other boats '
                'and hooks the marlin.',
                'It is the middle of the morning, and the fish does not surface. '
                'For hours the old man holds the line, the boat dragged steadily '
                'out to sea. The struggle that follows is written as a matter of '
                'endurance rather than plot: nothing happens quickly, and '
                'everything happens.',
            ]),
            ('Part 3 — The Long Wait', [
                'The marlin refuses to be landed, and Santiago talks to it as a '
                'brother.',
                'He is hurt, hungry and tired, and he keeps going because there '
                'is nothing else he knows how to do. The sea is not cruel; it is '
                'simply indifferent. The old man\'s dignity lies in continuing to '
                'behave well when no one is watching.',
            ]),
            ('Part 4 — The Fish Surfaces', [
                'The marlin finally leaps clear of the water: it is enormous, '
                'greater than the boat.',
                'Santiago recognises it as a worthy adversary, and worthiness is '
                'the only honor he wants. He wins the long fight, lashes the fish '
                'to the side of the boat and begins the slow sail home, unaware '
                'of how much of it will be taken from him.',
            ]),
            ('Part 5 — The Sharks', [
                'Sharks smell the fish and come, and Santiago defends his catch '
                'with an oar, a knife and a club.',
                'The fish is stripped to bones before he reaches the harbour. He '
                'sails home defeated in every measurable way and entirely '
                'unbroken. The reader is left to decide what it means to lose '
                'everything and keep something no one can take.',
            ]),
        ],
    },
    {
        'title': 'Lord of the Flies',
        'real_author': 'William Golding (1954)',
        'author': 'frank',
        'category': _('Mystery'),
        'summary': (
            'A reading of Lord of the Flies by William Golding (1954). After a '
            'plane crash strands a group of boys on a deserted island, they try '
            'to organise themselves into a civilised society — and slowly '
            'discover what is underneath. The selected chapters trace the slide '
            'from rules to hunt.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'allegory', 'adventure', 'coming-of-age'],
        'views': 5340,
        'chapters': [
            ('Chapter 1 — The Sound of the Shell', [
                'A boy called Ralph finds a conch shell on the beach and blows it '
                'to call the others.',
                'The boys gather, elect Ralph as leader, and explore the island. '
                'Piggy suggests they use the conch to speak one at a time, a rule '
                'that stands for whatever civilisation they still have. '
                'The hunting instinct appears early, in Jack, long before it has '
                'anything to hunt but the idea of hunting.',
            ]),
            ('Chapter 2 — Fire on the Mountain', [
                'The boys build a fire on the mountain to signal passing ships.',
                'The signal fire needs tending, and the tending needs a system, '
                'and the system needs a reason more urgent than fear. A small fire '
                'escapes and burns part of the island, and one of the younger boys '
                'is missing. The group\'s inability to keep a promise to itself is '
                'the first crack.',
            ]),
            ('Chapter 3 — Huts and Hunters', [
                'Ralph tries to build shelters while Jack hunts and finds only '
                'himself.',
                'The tension between work and play, order and appetite, hardens '
                'into a division. Simon understands the boys in a way neither '
                'leader can: their fear is not of the beast on the island but of '
                'the thing inside them.',
            ]),
            ('Chapter 4 — Painted Faces', [
                'The hunters put paint on their faces, and something changes.',
                'Painting is a mask, and behind a mask a person is free of being '
                'himself. They kill a pig at last and celebrate the power of it. '
                'Civilisation is reduced to habits, and habits can be dropped when '
                'they become inconvenient.',
            ]),
            ('Chapter 5 — The Beast from the Air', [
                'A dead airman falls from the sky with a parachute, and the boys '
                'believe they have found the beast.',
                'Ralph calls an assembly, and Jack attacks the rules themselves. '
                'The conch, once the instrument of order, is shouted down, and the '
                'group begins to split along the fault line that has been widening '
                'for four chapters.',
            ]),
            ('Chapter 8 — Gift for the Darkness', [
                'Jack makes his own tribe and demands that the beast be given a '
                'gift.',
                'The tribe kills a sow with terrible cruelty and plants its head '
                'on a stick. The head, the lord of the flies, speaks to Simon in '
                'the heat of a hallucination, telling him the beast is inside all '
                'of them. It is the centre of the book\'s argument.',
            ]),
            ('Chapter 12 — Cry of the Hunters', [
                'The tribe hunts Ralph across the island with fire, and the '
                'narrow, awful ending arrives.',
                'Smoke covers the island, and in the last pages a naval officer '
                'looks down in aesthetic disapproval. The boys are rescued into '
                'the world they failed to build for themselves. The reader is left '
                'with the question the officer never asks.',
            ]),
        ],
    },
    {
        'title': 'The Turn of the Screw',
        'real_author': 'Henry James (1898)',
        'author': 'bob',
        'category': _('Mystery'),
        'summary': (
            'A reading of The Turn of the Screw by Henry James (1898). A young '
            'governess takes charge of two children at a remote country house '
            'and becomes convinced that the estate is haunted by two former '
            'servants and that the children are in danger. The selected passages '
            'follow the governess\'s account.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'gothic', 'mystery', 'english', 'public-domain'],
        'views': 3620,
        'chapters': [
            ('Section 1 — The Manuscript', [
                'A gathering of friends listens while one of them reads an old '
                'manuscript, the testimony of a governess long dead.',
                'The frame is deliberate: the story is told second-hand, by a '
                'narrator who cannot verify it. From the first paragraph the '
                'reader is invited to doubt what is about to be reported, even as '
                'the storyteller insists on its truth.',
            ]),
            ('Section 2 — Arrival at Bly', [
                'The governess arrives at Bly, the country house, to care for '
                'Miles and Flora.',
                'The children are beautiful and disconcerting, and the household '
                'is unfailingly kind. The governess falls quickly in love with her '
                'position, and with the idea of what she owes the children. '
                'Already her account is shaped by a need to be the one who saves '
                'them.',
            ]),
            ('Section 3 — The Figure on the Tower', [
                'One evening the governess sees a man standing on the roof.',
                'No one else reports seeing him; the description she gives later '
                'matches Peter Quint, a former valet, though she does not yet '
                'know his name. The scene is the hinge of the whole story: '
                'something was seen, or something was imagined, and the text will '
                'not say which.',
            ]),
            ('Section 4 — The Second Figure', [
                'The governess sees a second figure, a woman, and is told that it '
                'is Miss Jessel, the former governess.',
                'The housekeeper, Mrs Grose, confirms the identities and grows '
                'frightened. From this point the strict reading of events is '
                'replaced by a reading of motives: the governess believes the dead '
                'mean to possess the children, and she sets out to stop them.',
            ]),
            ('Section 6 — The Threat Named', [
                'The governess decides that Miles and Flora know more than they '
                'admit.',
                'Miles is expelled from school for reasons nobody explains, and '
                'the silence is treated as further proof of corruption. The '
                'governess begins to filter every fact through her fear. The '
                'reader is asked, again and again, whether she is a witness or a '
                'cause.',
            ]),
            ('Section 10 — Flora and the Lake', [
                'Flora escapes with the governess and Mrs Grose to the lake, where '
                'the governess insists she sees Miss Jessel again.',
                'The child denies it, and the housekeeper sees nothing. The '
                'governess\'s authority over the household begins to break. '
                'The gap between what she sees and what others see is now the '
                'central problem of the story.',
            ]),
            ('Section 15 — The Final Struggle', [
                'The story narrows to a locked room and a conversation between the '
                'governess and Miles.',
                'She demands the truth from him and, in a moment that is argued '
                'over by every reader of the book, the child dies. The last lines '
                'are as ambiguous as the first. The reader must decide whether '
                'the governess saved the boy or destroyed him.',
            ]),
            ('Section 20 — The Unanswered Question', [
                'The manuscript closes without resolving its own mystery.',
                'Was Bly truly haunted? Was Miles possessed, or merely frightened '
                'by the woman who was supposed to protect him? Henry James leaves '
                'the evidence exactly as it is, and that refusal is the book\'s '
                'design. The horror is that no conclusion is ever offered.',
            ]),
        ],
    },
    {
        'title': 'Frankenstein',
        'real_author': 'Mary Shelley (1818)',
        'author': 'carol',
        'category': _('Science Fiction'),
        'summary': (
            'A reading of Frankenstein by Mary Shelley (1818). Victor Frankenstein, '
            'a young scientist, succeeds in creating a living being from dead '
            'matter — and abandons it in horror. The creature, rejected by '
            'everyone and taught only cruelty, turns against its maker. One of '
            'the founding works of science fiction.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'science-fiction', 'gothic', 'english', 'public-domain'],
        'views': 5460,
        'chapters': [
            ('Letter 1 — The Arctic', [
                'Robert Walton, an arctic explorer bound for the North Pole, writes '
                'to his sister about his mission and his loneliness.',
                'The framing narrative establishes the book\'s central weathers: '
                'ice, isolation, and a pursuit that is also an obsession. Before '
                'Frankenstein appears on the ice, the reader already understands '
                'that the search for knowledge can turn a seeker into a prisoner.',
            ]),
            ('Chapter 1 — Family and Ambition', [
                'Victor Frankenstein describes his Genevan childhood and his early '
                'fascination with natural philosophy.',
                'He reads the alchemists, then dismisses them, then returns to '
                'them. At university in Ingolstadt a professor warns him off, and '
                'another encourages him. His ambition — to discover the secret of '
                'life — is presented as a noble desire with an ignoble blinkered '
                'gaze.',
            ]),
            ('Chapter 4 — The Creation', [
                'Victor discovers how to give life to dead matter and assembles a '
                'human frame, taller and stronger than any man.',
                'The famous night: the creature opens one dull yellow eye, and '
                'Victor, terrified by what he has made, runs from his own creation. '
                'The modern science-fiction premise is born in a single act of '
                'refusal — a creator who abandons what he creates.',
            ]),
            ('Chapter 5 — The Death of William', [
                'Victor\'s younger brother William is found murdered, and the '
                'family servant Justine is accused.',
                'Victor glimpses the creature in the woods near the scene and '
                'explodes with guilt, but cannot bring himself to speak. Justine is '
                'executed for a killing she did not commit. The novel binds '
                'intellectual pride to innocent suffering as part of one chain.',
            ]),
            ('Chapter 7 — The Creature Speaks', [
                'On a mountain the creature finds Victor and, at last, makes him '
                'listen.',
                'Its story is the heart of the book. It learned language, kindness '
                'and grief by watching a family from hiding, and it learned hatred '
                'when they drove it away. The creature\'s eloquence forces the '
                'reader to weigh its suffering against its crimes.',
            ]),
            ('Chapter 11 — The Companion', [
                'The creature demands one gift: a companion like itself.',
                'Victor begins the work and then destroys what he has started. The '
                'promise broken, the creature responds with a threat that reaches '
                'into the heart of everything Victor loves. The bargain is the '
                'novel\'s moral pivot.',
            ]),
            ('Chapter 16 — Elizabeth and the End', [
                'The creature keeps its promise in the cruellest way possible, '
                'and Victor\'s world collapses.',
                'Everyone he loved is dead, and the pursuit to the arctic begins. '
                'The book becomes a chase across ice, with two figures bound '
                'together by creation and destruction. The scientist cannot stop '
                'being responsible for what he made.',
            ]),
            ('Chapter 19 — Fire in the Ice', [
                'Victor pursues the creature to the frozen sea, where Walton\'s '
                'ship finds him.',
                'He tells the whole story to Walton as a warning. The creature '
                'appears one last time and grieves over its maker\'s death before '
                'disappearing into the dark. The warning stands: knowledge without '
                'care is a kind of violence.',
            ]),
            ('Chapter 24 — The Ghost of the Maker', [
                'The final letters close the frame of the story.',
                'Walton turns his ship around and agrees to live. The creature, '
                'having lost the only person whose attention it wanted, goes to '
                'its own ending. Mary Shelley\'s argument is not against science '
                'but against the refusal to love what you make.',
            ]),
            ('Appendix — Author\'s Note', [
                'Shelley describes the summer of 1816 — the "year without a summer" '
                '— when a ghost-story contest at Villa Diodati produced the idea.',
                'The book was written by a young woman of eighteen, and the '
                'context matters: the same anxiety about human power over nature '
                'that drives Victor drives the novel\'s lasting influence. It is '
                'the oldest science-fiction premise and the most modern.',
            ]),
        ],
    },
    {
        'title': 'The War of the Worlds',
        'real_author': 'H. G. Wells (1898)',
        'author': 'carol',
        'category': _('Science Fiction'),
        'summary': (
            'A reading of The War of the Worlds by H. G. Wells (1898). The unnamed '
            'narrator recounts how Martians invade England, destroy its armies, '
            'and force the survivors into hiding. Wells wrote the first great '
            'invasion story, and its cold-eyed logic about who survives still '
            'feels contemporary.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'science-fiction', 'english', 'public-domain'],
        'views': 4560,
        'chapters': [
            ('Book I, Ch. 1 — The Eve of the War', [
                'The narrator opens with an essay on human complacency and the '
                'watching eyes of a colder planet.',
                'Wells sets a tone of reportage, not fantasy: this is told as a '
                'thing that could happen. The Martians are said to be an older '
                'civilisation, and the danger is not their malice but their '
                'indifference. The Martian cylinders are already falling when the '
                'chapter ends.',
            ]),
            ('Book I, Ch. 2 — The Falling Star', [
                'A cylinder lands on Horsell Common, near the narrator\'s home in '
                'Woking.',
                'A crowd gathers to stare at the strange metal cylinder while '
                'experts offer theories. It is a masterclass in the ordinary '
                'response to the extraordinary: people stand around, decide it is '
                'harmless, and go home to tea. The mistake will cost them '
                'everything.',
            ]),
            ('Book I, Ch. 5 — The Heat-Ray', [
                'The Martians emerge from the cylinder, and the first encounter '
                'ends in slaughter.',
                'A delegation of civilians waves a white flag and is destroyed by '
                'a beam of light. Wells names it the Heat-Ray, and the reader '
                'understands instantly that the technology gap is absolute. The '
                'soldiers who later approach with artillery learn the same lesson.',
            ]),
            ('Book I, Ch. 10 — The Advance', [
                'The fighting-machines stride over the countryside, and the '
                'narrator flees.',
                'The army is routed, and the narrator\'s attempt to return to his '
                'wife separates them. From here the book is a survival story as '
                'much as an invasion story, and the observer\'s fear is written '
                'more vividly than the battles.',
            ]),
            ('Book I, Ch. 13 — The Thunder Child', [
                'An ironclad ship, the Thunder Child, destroys a fighting-machine '
                'as it escorts a convoy of refugees.',
                'It is the one moment of human triumph in the war, and it is '
                'written with real pathos. The ship goes down with the enemy, and '
                'the reader understands that victory, on this scale, is measured '
                'in moments of dignity rather than in territory.',
            ]),
            ('Book II, Ch. 2 — Under the Ruins', [
                'The narrator takes shelter in an empty house that collapses '
                'during the Martian advance.',
                'Trapped with a half-mad curate, he watches the Martian camps from '
                'a hole. The novel\'s most claustrophobic passages are here, where '
                'humanity is reduced to peeping at its replacement. The curate\'s '
                'despair is a warning about what fear does to the mind.',
            ]),
            ('Book II, Ch. 8 — Dead London', [
                'The narrator emerges into a silent, emptied city.',
                'London is a stage of abandoned houses and quiet roads. The scale '
                'of the omission and the grief feel oddly peaceful, and Wells uses '
                'the emptiness to show what had been taken for granted: crowds, '
                'noise, the assumed permanence of daily life.',
            ]),
            ('Book II, Ch. 9 — The Martians Die', [
                'The narrator discovers the Martians dead, killed by bacteria to '
                'which humanity is immune.',
                'There is no human heroism in the victory, and that is the point. '
                'The novel refuses to flatter us: survival is a matter of '
                'biology, not courage. The ending is relief without triumph.',
            ]),
            ('Book II, Ch. 10 — Epilogue', [
                'The narrator returns to his wife and reflects on what the invasion '
                'meant.',
                'Wells closes with a plea for confidence in the future despite the '
                'scale of the threat, and a warning that the lesson has not been '
                'learned. The book\'s final image is of ordinary life resumed — '
                'and the awareness that it is always conditional.',
            ]),
        ],
    },
    {
        'title': 'The Time Machine',
        'real_author': 'H. G. Wells (1895)',
        'author': 'bob',
        'category': _('Science Fiction'),
        'summary': (
            'A reading of The Time Machine by H. G. Wells (1895). An inventor in '
            'Victorian London builds a machine that carries him to the year '
            '802,701, where he finds humanity split into the gentle Eloi and the '
            'underground Morlocks. The novella that put time travel on the map.'
        ),
        'status': Novel.Status.COMPLETED,
        'tags': ['classic', 'science-fiction', 'english', 'public-domain', 'adventure'],
        'views': 3980,
        'chapters': [
            ('Chapter 1 — The Fourth Dimension', [
                'At a dinner party the Time Traveller argues that time is simply '
                'another dimension.',
                'His guests are puzzled and amused, and the conversation wanders '
                'into spaces shaped like the scientific debates of the 1890s. He '
                'promises to prove his claim, and the promise is the premise of '
                'the novella: a scientific idea taken seriously as a story.',
            ]),
            ('Chapter 2 — The Dinner', [
                'A week later the guests return to find their host late and '
                'dishevelled.',
                'He tells them he has just travelled through time and shows them '
                'the machine. This chapter is a scene, not a journey: it exists to '
                'place the audience in the position of the reader, hearing an '
                'impossible account and choosing whether to believe it.',
            ]),
            ('Chapter 3 — Into the Future', [
                'The Time Traveller sends the machine forward for the first time.',
                'The world outside the window speeds through days and nights and '
                'then through seasons, then years. The sensation of acceleration '
                'is what makes the sequence work. He stops in the far future and '
                'steps out into a world of strange, gentle people.',
            ]),
            ('Chapter 4 — The Eloi', [
                'The Eloi are small, kind, playful and utterly without curiosity or '
                'fear.',
                'They live on fruit and spend their days in gardens and ruined '
                'buildings, and the Traveller assumes he has found the end of '
                'history: humanity perfected into innocence. The reader is allowed '
                'to share his assumption for a few pages before it is broken.',
            ]),
            ('Chapter 5 — The Morlocks', [
                'The Traveller realises the Eloi and the Morlocks are two halves of '
                'one species.',
                'The Morlocks live underground, feed the Eloi, and are the reason '
                'the Eloi have no fear. The class division of the Victorian world '
                'has become a species division, and the Traveller\'s horror is '
                'aimed at what his own society might become.',
            ]),
            ('Chapter 8 — The Far Future', [
                'Travelling thirty million years forward, the Traveller sees the '
                'earth dying.',
                'The sun is red, the cold is enormous, and the last living things '
                'are perhaps crabs and moss. The scale of the chapter is '
                'cosmological: the traveller is not visiting another era but the '
                'end of everything.',
            ]),
            ('Chapter 9 — The Return', [
                'The Traveller returns to the present and tells his story once '
                'more, in the same room, to the same guests.',
                'Then, on a second journey, he does not come back — or he comes '
                'back somewhere no one can follow. The novella leaves the fate of '
                'its hero open, and asks the reader to keep an uncomfortable '
                'vigilance about the future.',
            ]),
            ('Chapter 16 — The Epilogue', [
                'The narrator reflects on what was seen and what was not settled.',
                'Whether the Traveller ever returned, and what future he chose, '
                'remains unknown. Wells ends on a note of humble uncertainty '
                'about the human capacity to understand its own future, which is '
                'why the book is still read.',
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
    # The Great Gatsby
    ('The Great Gatsby', 0, 'erin', 'The green light at the end of the dock is the whole book in one image.', None, ['alice', 'dave'], False),
    ('The Great Gatsby', 0, 'dave', '第一章的敘述者選得很好，Nick 既是局內人又是旁觀者。', None, ['alice'], False),
    ('The Great Gatsby', 0, 'frank', 'その緑の光の象徴性が、読み終えた後まで残りますね。', None, ['alice', 'carol'], False),
    ('The Great Gatsby', 1, 'carol', 'Долина пепла — самое страшное место в книге, гораздо страшнее любой смерти.', None, ['bob', 'erin'], False),
    ('The Great Gatsby', 1, 'bob', 'La forma en que Fitzgerald describe el desierto industrial es brutal.', None, [], False),
    ('The Great Gatsby', 1, 'alice', 'Thank you — the valley of ashes is where the dream is already dead.', 'carol', [], False),
    ('The Great Gatsby', 4, 'frank', 'The reunion at Nick\'s house is so awkward and so tender at once.', None, ['alice'], False),
    ('The Great Gatsby', 7, 'erin', '最後一句真的寫得極好，這個故事從一開始就注定失敗。', None, ['alice'], False),
    ('The Great Gatsby', 7, 'frank', '그 마지막 문장은 영어로 읽어야 제 맛이죠.', None, [], False),
    # Animal Farm
    ('Animal Farm', 0, 'frank', 'Old Major\'s speech is a perfect example of rhetoric that feels noble until you see who owns it.', None, ['erin', 'bob'], False),
    ('Animal Farm', 4, 'bob', 'La façon dont le vent est retourné contre Snowball est glaçante.', None, [], False),
    ('Animal Farm', 6, 'carol', 'Правка заповедей на стене — гениальный образ. Это вся история цензуры.', None, ['erin'], False),
    ('Animal Farm', 9, 'dave', '"All animals are equal, but some are more equal than others" — 這句永遠不會過時。', None, ['erin', 'frank'], False),
    # Of Mice and Men
    ('Of Mice and Men', 0, 'dave', 'The dream is stated so early that you know it is doomed from the first page.', None, ['frank'], False),
    ('Of Mice and Men', 4, 'erin', '那一章我幾乎停下來不敢往下讀，太難受了。', None, ['dave'], False),
    ('Of Mice and Men', 5, 'frank', 'Die letzte Szene am Fluss ist fast unerträglich still.', None, ['dave'], False),
    # The Old Man and the Sea
    ('The Old Man and the Sea', 0, 'frank', 'Eighty-four days — Hemingway tells you everything about the old man with a single number.', None, ['erin'], False),
    ('The Old Man and the Sea', 2, 'carol', 'Старик разговаривает с рыбой как с братом — это и есть главная мысль.', None, [], False),
    ('The Old Man and the Sea', 4, 'erin', 'The sharks are not the villains; the sea is simply indifferent.', None, ['frank', 'bob'], False),
    # Lord of the Flies
    ('Lord of the Flies', 0, 'bob', 'The conch as a symbol of rules is introduced so quietly that you almost miss it.', None, ['frank'], False),
    ('Lord of the Flies', 3, 'dave', '塗在臉上的顏料就是他們放縱自己的藉口。', None, [], False),
    ('Lord of the Flies', 5, 'frank', 'カキの頭が語りかける場面、読んでいて息が止まりました。', None, ['bob'], True),
    # The Turn of the Screw
    ('The Turn of the Screw', 0, 'carol', 'The frame narrative is doing so much work — you are doubting the story before it starts.', None, ['bob'], False),
    ('The Turn of the Screw', 2, 'bob', 'Ist die Gestalt auf dem Turm wirklich da? James lässt einen absichtlich zweifeln.', None, ['carol'], False),
    ('The Turn of the Screw', 7, 'frank', '那個結局我到現在還不敢確定自己在讀什麼。', None, ['bob'], False),
    # Frankenstein
    ('Frankenstein', 2, 'carol', 'The night the creature opens its eye — the birth of science fiction in one paragraph.', None, ['dave', 'frank'], False),
    ('Frankenstein', 4, 'erin', '生物低聲說話的時候，我反而害怕的對象變成了 Victor。', None, ['carol'], False),
    ('Frankenstein', 5, 'frank', 'Существо учится любить, наблюдая за семьёй — это самая печальная часть книги.', None, ['carol'], False),
    # The War of the Worlds
    ('The War of the Worlds', 1, 'frank', 'The crowd standing around the cylinder is the most English thing in the book.', None, ['carol'], False),
    ('The War of the Worlds', 5, 'dave', '半瘋的牧師那一章，比火星人本身更讓人不安。', None, ['carol'], False),
    ('The War of the Worlds', 7, 'bob', 'That humanity survives by bacteria and not by courage is Wells being brutally honest.', None, ['carol', 'frank'], False),
    # The Time Machine
    ('The Time Machine', 3, 'carol', 'The eloi and the morlocks — the Victorian class system turned into two species.', None, ['bob'], False),
    ('The Time Machine', 5, 'erin', '三十萬年後的地球那一章，讀起來像一首輓歌。', None, [], False),
    ('The Time Machine', 6, 'frank', 'タイムトラベラーが帰ってこない終わり方が、かえって忘れられない。', None, ['bob'], False),
]

# A deleted comment, to show the soft-delete state on the reader page.
DELETED_COMMENT = {
    'username': 'frank',
    'chapter': ('The Great Gatsby', 0),
    'text': 'This was a duplicate post, sorry!',
}

# Threaded discussion board posts.
DISCUSSIONS = [
    {
        'user': 'frank',
        'title': 'What are you reading this month?',
        'body': 'Looking for recommendations. I am rereading the classics for the first time since school. Where should I start?',
        'novel': None,
        'replies': [
            ('erin', 'Start with *Animal Farm* if you want something short. *The Old Man and the Sea* if you want something calm.', None, ['frank']),
            ('alice', 'Thank you for the kind words, Erin!', 'erin', []),
            ('carol', 'If you have not read *Frankenstein*, start there. It is short and it will change how you read science fiction.', None, ['frank', 'bob']),
        ],
    },
    {
        'user': 'carol',
        'title': 'Discussion: which ending hits hardest?',
        'body': 'I keep thinking about endings. *Of Mice and Men* and *The Great Gatsby* both break your heart, but in completely different ways.',
        'novel': 'Of Mice and Men',
        'replies': [
            ('alice', 'The Great Gatsby ending feels like grief; Of Mice and Men feels like a mercy that is also a murder.', None, ['carol']),
            ('dave', 'My rule: an ending works if the last line re-reads the whole book. Both of these do.', None, ['carol', 'frank']),
            ('carol', 'That is a much more disciplined rule than mine, Dave. Noted.', 'dave', []),
        ],
    },
    {
        'user': 'bob',
        'title': 'Spoilers: The Turn of the Screw — what did you decide?',
        'body': 'I finished it last night. Is Bly actually haunted, or is the governess imagining all of it? What did everyone else decide?',
        'novel': 'The Turn of the Screw',
        'replies': [
            ('erin', 'I think the ambiguity is the whole point. The moment you decide, you lose it.', None, ['bob']),
            ('frank', 'And the ending with Miles. That last page broke me a little.', None, []),
        ],
    },
    {
        'user': 'erin',
        'title': 'Weekly reading thread',
        'body': 'Post what you are reading, what you finished, and what you dropped. No judgement.',
        'novel': None,
        'replies': [
            ('dave', 'Finished *Of Mice and Men*. Cried on a bus. Ten out of ten.', None, ['erin']),
            ('carol', 'Reading *Frankenstein* and taking notes. Twelve pages of notes so far.', None, []),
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
    ('alice', Notification.Kind.REPLY, 'Erin replied to your comment on The Great Gatsby.', ''),
    ('alice', Notification.Kind.NEW_CHAPTER, 'Dave is reading The Great Gatsby.', ''),
    ('bob', Notification.Kind.REPLY, 'Frank replied in "Spoilers: The Turn of the Screw".', ''),
]

# Reports in the moderation queue.
REPORTS = [
    ('erin', 'comment', 'Spoiler posted without a warning on a chapter that has none.'),
    ('frank', 'novel', 'The summary contains a plot point from the final chapter.'),
]

RATINGS = {
    'The Great Gatsby': {'erin': 5, 'dave': 4, 'frank': 5, 'bob': 4},
    'Animal Farm': {'frank': 5, 'carol': 4, 'bob': 3},
    'Of Mice and Men': {'frank': 5, 'erin': 4, 'dave': 5, 'carol': 3, 'alice': 4},
    'The Old Man and the Sea': {'dave': 5, 'erin': 4, 'frank': 4},
    'Lord of the Flies': {'frank': 5, 'erin': 5, 'bob': 4},
    'The Turn of the Screw': {'carol': 4, 'erin': 3},
    'Frankenstein': {'erin': 5, 'carol': 4, 'frank': 3},
    'The War of the Worlds': {'carol': 5, 'dave': 4, 'erin': 4, 'frank': 5},
    'The Time Machine': {'frank': 4, 'bob': 4},
}

FAVORITES = {
    'The Great Gatsby': ['erin', 'dave', 'frank', 'carol'],
    'Animal Farm': ['frank', 'carol'],
    'Of Mice and Men': ['frank', 'erin', 'dave', 'alice', 'carol'],
    'The Old Man and the Sea': ['dave', 'erin', 'frank', 'bob'],
    'Lord of the Flies': ['frank', 'erin', 'bob', 'alice'],
    'The Turn of the Screw': ['carol', 'erin'],
    'Frankenstein': ['erin', 'carol', 'frank', 'alice'],
    'The War of the Worlds': ['carol', 'dave', 'erin', 'frank', 'bob'],
    'The Time Machine': ['frank', 'bob', 'erin'],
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
    'erin': [('The Great Gatsby', 2), ('Animal Farm', 1), ('Of Mice and Men', 3)],
    'dave': [('The Great Gatsby', 1), ('The Old Man and the Sea', 0)],
    'frank': [('Animal Farm', 1), ('Lord of the Flies', 2)],
    'carol': [('Frankenstein', 0)],
    'bob': [('The Time Machine', 0)],
}

OUTLINES = {
    'The Great Gatsby': [
        ('The green light', 'Symbol of the unreachable dream — keep it distant in every scene.'),
        ('The eyes of Eckleburg', 'A billboard watching the valley of ashes; a false god of advertising.'),
        ('Ending', 'The boats against the current — the past cannot be recovered.'),
    ],
    'Animal Farm': [
        ('The commandments', 'Each revision should be visible to the reader before it is to the animals.'),
        ('Boxer', 'The loyal worker whose strength is spent and then sold.'),
    ],
    'Frankenstein': [
        ('The frame', 'Walton and the creature both tell Victor\'s story from outside.'),
        ('The companion', 'The one mercy Victor could give, and refuses.'),
    ],
    'The War of the Worlds': [
        ('The ordinary response', 'People decide the cylinder is harmless before they understand it.'),
        ('Bacteria', 'The victory is biology, not heroism.'),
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
        self._seed_covers(novels)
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

    # Per-book colour themes (sky top, sky bottom, foreground, accent).
    COVER_THEMES = {
        'The Great Gatsby': ((10, 20, 48), (46, 62, 104), (8, 12, 26), (86, 230, 160)),
        'Animal Farm': ((150, 176, 198), (222, 206, 168), (92, 46, 30), (198, 74, 58)),
        'Of Mice and Men': ((236, 206, 150), (247, 228, 190), (92, 108, 66), (120, 84, 46)),
        'The Old Man and the Sea': ((236, 176, 104), (250, 224, 168), (18, 78, 110), (246, 250, 252)),
        'Lord of the Flies': ((120, 150, 120), (232, 205, 160), (34, 74, 50), (206, 92, 54)),
        'The Turn of the Screw': ((44, 40, 58), (120, 112, 132), (26, 22, 34), (196, 184, 214)),
        'Frankenstein': ((36, 52, 60), (96, 120, 110), (18, 36, 30), (206, 236, 220)),
        'The War of the Worlds': ((52, 28, 26), (168, 78, 40), (24, 14, 12), (250, 196, 108)),
        'The Time Machine': ((24, 34, 64), (86, 86, 128), (18, 18, 34), (236, 180, 96)),
    }

    def _seed_covers(self, novels):
        """Generate a scene-illustration cover JPEG for each novel without one.

        Each book gets its own hand-drawn silhouette scene (sky gradient,
        landscape, thematic figures) plus the title — no author name — so the
        book reads as if the demo uploader wrote it. Files land in
        MEDIA_ROOT/covers and are attached to the novel. Idempotent: a novel
        that already has a cover is left untouched.
        """
        from pathlib import Path

        from django.conf import settings
        from PIL import Image, ImageDraw, ImageFont

        covers_dir = Path(settings.MEDIA_ROOT) / 'covers'
        covers_dir.mkdir(parents=True, exist_ok=True)

        def _font(size):
            for name in ('DejaVuSerif-Bold.ttf', 'DejaVuSans-Bold.ttf',
                         'georgiab.ttf', 'arialbd.ttf', 'arial.ttf', 'timesbd.ttf'):
                try:
                    return ImageFont.truetype(name, size)
                except OSError:
                    continue
            try:
                return ImageFont.load_default(size=size)
            except TypeError:
                return ImageFont.load_default()

        def _wrap(draw, text, font, max_width):
            words, lines, line = text.split(), [], ''
            for word in words:
                trial = (line + ' ' + word).strip()
                if draw.textlength(trial, font=font) <= max_width:
                    line = trial
                else:
                    if line:
                        lines.append(line)
                    line = word
            if line:
                lines.append(line)
            return lines

        def _gradient(img, draw, top, bottom):
            W, H = img.size
            for y in range(H):
                f = y / (H - 1)
                col = tuple(int(top[i] + (bottom[i] - top[i]) * f) for i in range(3))
                draw.line([(0, y), (W, y)], fill=col)

        W, H = 600, 900
        horizon = int(H * 0.62)

        def _stars(draw, n, seed, top, bottom):
            import random
            rnd = random.Random(seed)
            for _ in range(n):
                x = rnd.randint(20, W - 20)
                y = rnd.randint(20, horizon - 40)
                r = rnd.choice([1, 1, 2])
                draw.ellipse([x, y, x + r, y + r], fill=(240, 244, 255))

        def scene_gatsby(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['The Great Gatsby']
            _gradient(img, draw, top, bot)
            _stars(draw, 90, 1, top, bot)
            # Distant shore + mansion silhouette.
            draw.rectangle([0, horizon, W, H], fill=(14, 26, 48))
            # Mansion block with peaked roof and lit windows.
            mx, mw = 330, 220
            draw.rectangle([mx, horizon - 150, mx + mw, horizon], fill=fg)
            draw.polygon([(mx - 14, horizon - 150), (mx + mw // 2, horizon - 210),
                          (mx + mw + 14, horizon - 150)], fill=fg)
            for r in range(3):
                for c in range(4):
                    wx = mx + 26 + c * 48
                    wy = horizon - 130 + r * 40
                    draw.rectangle([wx, wy, wx + 22, wy + 24], fill=(250, 214, 132))
            # Water + dock reaching toward the green light.
            draw.rectangle([0, horizon - 6, mx, horizon + 6], fill=(10, 20, 40))
            draw.line([(0, horizon), (mx - 20, horizon)], fill=(60, 84, 120), width=4)
            # Green light at the far dock end.
            draw.ellipse([44, horizon - 16, 56, horizon - 4], fill=accent)
            draw.ellipse([40, horizon - 20, 60, horizon], outline=accent, width=2)

        def scene_animal_farm(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['Animal Farm']
            _gradient(img, draw, top, bot)
            draw.rectangle([0, horizon, W, H], fill=(150, 138, 96))
            # Rolling field line.
            draw.polygon([(0, horizon + 30), (W, horizon - 10), (W, H), (0, H)],
                         fill=(168, 152, 104))
            # Barn.
            bx, bw = 170, 260
            draw.rectangle([bx, horizon - 170, bx + bw, horizon], fill=fg)
            draw.polygon([(bx - 20, horizon - 170), (bx + bw // 2, horizon - 250),
                          (bx + bw + 20, horizon - 170)], fill=(72, 34, 22))
            # Barn door.
            draw.rectangle([bx + bw // 2 - 36, horizon - 92, bx + bw // 2 + 36, horizon],
                           fill=(52, 24, 16))
            # White X on the door (classic barn).
            draw.line([(bx + bw // 2 - 36, horizon - 92), (bx + bw // 2 + 36, horizon)],
                      fill=(220, 210, 186), width=4)
            draw.line([(bx + bw // 2 + 36, horizon - 92), (bx + bw // 2 - 36, horizon)],
                      fill=(220, 210, 186), width=4)
            # Pig silhouettes in front.
            for px in (90, 150, 470, 520):
                draw.ellipse([px, horizon - 26, px + 54, horizon + 6], fill=(44, 24, 18))
                draw.ellipse([px + 44, horizon - 22, px + 64, horizon - 2], fill=(44, 24, 18))
            # Rising sun accent.
            draw.ellipse([W - 150, 70, W - 30, 190], fill=accent)

        def scene_mice(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['Of Mice and Men']
            _gradient(img, draw, top, bot)
            # Sun.
            draw.ellipse([W // 2 - 90, 150, W // 2 + 90, 330], fill=(250, 226, 160))
            # Hills.
            draw.polygon([(0, horizon), (W, horizon - 40), (W, H), (0, H)],
                         fill=(172, 168, 104))
            draw.polygon([(0, horizon + 40), (W, horizon + 10), (W, H), (0, H)],
                         fill=(120, 134, 78))
            # River running to the horizon.
            draw.polygon([(W * 0.28, H), (W * 0.5, horizon + 20),
                          (W * 0.68, horizon + 30), (W * 0.52, H)], fill=(78, 128, 152))
            draw.polygon([(W * 0.30, H), (W * 0.51, horizon + 26),
                          (W * 0.64, horizon + 34), (W * 0.50, H)],
                         outline=(214, 232, 236), width=3)
            # Big tree on the right.
            draw.rectangle([W - 128, horizon - 30, W - 112, horizon + 150],
                           fill=(72, 52, 30))
            draw.ellipse([W - 220, horizon - 140, W - 20, horizon + 30],
                         fill=(88, 116, 58))
            # Two figures seated by the river: a large gentle one and a smaller one.
            base = horizon + 56
            # Larger figure (Lennie).
            draw.ellipse([200, base - 120, 268, base - 52], fill=fg)          # head
            draw.polygon([(196, base - 60), (272, base - 60),
                          (286, base), (182, base)], fill=fg)                    # body
            draw.polygon([(286, base - 40), (330, base - 20),
                          (322, base + 4), (284, base)], fill=fg)                # arm
            # Smaller figure (George).
            draw.ellipse([320, base - 104, 372, base - 52], fill=fg)
            draw.polygon([(316, base - 58), (376, base - 58),
                          (386, base), (306, base)], fill=fg)
            # Hats.
            draw.ellipse([196, base - 132, 272, base - 104], fill=(60, 46, 32))
            draw.ellipse([316, base - 116, 376, base - 92], fill=(60, 46, 32))

        def scene_old_man(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['The Old Man and the Sea']
            _gradient(img, draw, top, bot)
            # Sun low over the sea.
            draw.ellipse([W // 2 - 110, horizon - 150, W // 2 + 110, horizon + 70],
                         fill=(252, 236, 190))
            # Sea.
            draw.rectangle([0, horizon, W, H], fill=(20, 86, 120))
            for y in range(horizon, H, 26):
                draw.line([(0, y), (W, y - 6)], fill=(28, 100, 136), width=3)
            # Skiff silhouette.
            sx, sy = 150, horizon + 90
            draw.polygon([(sx, sy), (sx + 160, sy), (sx + 132, sy + 34),
                          (sx + 24, sy + 34)], fill=(14, 40, 56))
            # Old man seated, back bent, holding line.
            draw.ellipse([sx + 92, sy - 44, sx + 124, sy - 12], fill=(18, 30, 40))
            draw.polygon([(sx + 96, sy - 16), (sx + 120, sy - 16),
                          (sx + 128, sy + 8), (sx + 90, sy + 8)], fill=(18, 30, 40))
            draw.line([(sx + 118, sy - 30), (sx + 250, sy - 150)], fill=accent, width=2)
            # Leaping marlin.
            fx, fy = 330, horizon - 40
            draw.polygon([(fx, fy + 20), (fx + 150, fy - 60), (fx + 260, fy + 10),
                          (fx + 150, fy + 30)], fill=(230, 238, 244))
            draw.polygon([(fx + 250, fy + 6), (fx + 320, fy - 30), (fx + 320, fy + 40)],
                         fill=(210, 222, 232))
            draw.ellipse([fx + 40, fy + 4, fx + 56, fy + 20], fill=(20, 40, 56))

        def scene_flies(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['Lord of the Flies']
            _gradient(img, draw, top, bot)
            # Sea strip.
            draw.rectangle([0, horizon - 120, W, horizon], fill=(60, 120, 140))
            # Mountain with smoke.
            draw.polygon([(0, horizon), (220, 180), (460, horizon)], fill=(54, 78, 58))
            draw.polygon([(200, 190), (260, 110), (340, 200)], fill=(44, 64, 48))
            smoke = [(W // 2 + i * 6, 120 - i * 5) for i in range(10)]
            for i, (sx, sy) in enumerate(smoke):
                r = 14 + i * 3
                draw.ellipse([sx - r, sy - r, sx + r, sy + r],
                             outline=(150, 150, 150), width=2)
            # Beach.
            draw.polygon([(0, horizon), (W, horizon - 10), (W, H), (0, H)],
                         fill=(206, 186, 140))
            draw.rectangle([0, horizon - 20, W, horizon], fill=(60, 120, 140))
            # Boy blowing conch.
            bx, by = 250, horizon + 130
            draw.ellipse([bx, by - 40, bx + 34, by - 6], fill=fg)
            draw.polygon([(bx + 4, by - 4), (bx + 30, by - 4),
                          (bx + 38, by + 70), (bx - 4, by + 70)], fill=fg)
            draw.ellipse([bx + 30, by - 30, bx + 60, by - 10], fill=(234, 224, 200))

        def scene_screw(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['The Turn of the Screw']
            _gradient(img, draw, top, bot)
            # Moon.
            draw.ellipse([80, 90, 180, 190], fill=(214, 206, 224))
            # Manor.
            draw.rectangle([0, horizon, W, H], fill=(20, 18, 28))
            bx, bw = 150, 300
            draw.rectangle([bx, horizon - 200, bx + bw, horizon], fill=fg)
            draw.polygon([(bx - 16, horizon - 200), (bx + bw // 2, horizon - 260),
                          (bx + bw + 16, horizon - 200)], fill=fg)
            # Tower on the roof with a standing figure.
            tx = bx + bw - 60
            draw.rectangle([tx, horizon - 300, tx + 60, horizon - 200], fill=fg)
            draw.polygon([(tx - 8, horizon - 300), (tx + 30, horizon - 340),
                          (tx + 68, horizon - 300)], fill=fg)
            draw.ellipse([tx + 22, horizon - 330, tx + 38, horizon - 314], fill=(10, 8, 14))
            # Lit windows.
            for wx in (bx + 40, bx + 120, bx + 200):
                draw.rectangle([wx, horizon - 150, wx + 30, horizon - 100],
                               fill=(240, 200, 120))
            # Misty lake in front.
            draw.rectangle([0, horizon, W, H], fill=(54, 58, 74))
            draw.ellipse([W - 160, horizon + 30, W - 20, horizon + 100],
                         outline=(120, 124, 144), width=2)

        def scene_frankenstein(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['Frankenstein']
            _gradient(img, draw, top, bot)
            # Lightning bolts.
            for lx in (90, 500):
                draw.line([(lx, 40), (lx + 40, 150), (lx + 10, 160), (lx + 60, 260)],
                          fill=(210, 240, 220), width=4)
            # Laboratory / gothic window.
            draw.rectangle([130, 120, 470, 560], fill=(10, 24, 20))
            draw.rectangle([130, 120, 470, 560], outline=(150, 190, 172), width=6)
            draw.line([(300, 120), (300, 560)], fill=(150, 190, 172), width=4)
            draw.line([(130, 340), (470, 340)], fill=(150, 190, 172), width=4)
            draw.arc([150, 150, 290, 330], 200, 340, fill=(150, 190, 172), width=4)
            draw.arc([310, 150, 450, 330], 200, 340, fill=(150, 190, 172), width=4)
            # Floor + shrouded figure.
            draw.rectangle([0, 600, W, H], fill=(12, 22, 18))
            fx = 360
            draw.ellipse([fx, 470, fx + 90, 560], fill=(6, 14, 10))
            draw.polygon([(fx + 4, 540), (fx + 86, 540), (fx + 100, 720),
                          (fx - 10, 720)], fill=(6, 14, 10))
            # Scientist silhouette.
            sx, sy = 170, 560
            draw.ellipse([sx, sy, sx + 44, sy + 44], fill=(4, 10, 8))
            draw.polygon([(sx + 2, sy + 40), (sx + 42, sy + 40),
                          (sx + 56, sy + 150), (sx - 12, sy + 150)], fill=(4, 10, 8))

        def scene_war(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['The War of the Worlds']
            _gradient(img, draw, top, bot)
            # Burning sky glow.
            draw.ellipse([W // 2 - 220, horizon - 260, W // 2 + 220, horizon - 20],
                         fill=(210, 110, 50))
            draw.rectangle([0, horizon, W, H], fill=(30, 18, 14))
            # Distant town silhouettes + flames.
            for x in range(0, W, 60):
                h = 40 + (x * 7) % 80
                draw.rectangle([x, horizon - h, x + 46, horizon], fill=(16, 10, 8))
            for fx in (80, 240, 420, 520):
                draw.polygon([(fx, horizon - 30), (fx + 18, horizon - 90),
                              (fx + 36, horizon - 30)], fill=(250, 150, 60))
            # Martian tripod.
            cx = 320
            draw.ellipse([cx - 60, 200, cx + 60, 300], fill=fg)
            draw.line([(cx - 40, 290), (cx - 150, 620)], fill=fg, width=14)
            draw.line([(cx + 40, 290), (cx + 170, 620)], fill=fg, width=14)
            draw.line([(cx, 290), (cx + 10, 640)], fill=fg, width=14)
            draw.ellipse([cx - 44, 236, cx - 20, 260], fill=(250, 210, 120))
            draw.ellipse([cx + 20, 236, cx + 44, 260], fill=(250, 210, 120))
            # Heat-ray beam.
            draw.polygon([(cx - 22, 250), (cx + 22, 250), (cx + 90, 120),
                          (cx - 90, 120)], fill=(252, 240, 170))
            draw.polygon([(cx - 12, 250), (cx + 12, 250), (cx + 60, 150),
                          (cx - 60, 150)], fill=(255, 250, 220))

        def scene_time(img, draw):
            top, bot, fg, accent = self.COVER_THEMES['The Time Machine']
            _gradient(img, draw, top, bot)
            # Far-future red sun.
            draw.ellipse([W // 2 - 110, 150, W // 2 + 110, 370], fill=(214, 96, 60))
            # Time vortex rings.
            for r in range(60, 300, 28):
                draw.arc([W // 2 - r, 260 - r // 2, W // 2 + r, 260 + r // 2],
                         200, 340, fill=(190, 200, 244), width=2)
            # Desolate far-future horizon.
            draw.polygon([(0, horizon), (W // 3, horizon - 40),
                          (W, horizon - 10), (W, H), (0, H)], fill=(24, 22, 32))
            # Brass time machine: a spoked wheel on a small saddle, fully above the plate.
            cx, cy, rad = W // 2, horizon - 40, 150
            draw.ellipse([cx - rad - 14, cy - rad - 14, cx + rad + 14, cy + rad + 14],
                         fill=(34, 26, 16))
            draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                         outline=accent, width=10)
            import math
            for k in range(8):
                a = math.radians(k * 45)
                draw.line([(cx, cy), (cx + rad * math.cos(a), cy + rad * math.sin(a))],
                          fill=accent, width=5)
            draw.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=accent)
            draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(34, 26, 16))
            # Lever / control rod.
            draw.line([(cx, cy - rad - 14), (cx, cy - rad - 60)], fill=accent, width=6)
            draw.ellipse([cx - 10, cy - rad - 74, cx + 10, cy - rad - 54], fill=accent)
            # Small saddle base on the horizon.
            draw.polygon([(cx - 60, cy + rad + 20), (cx + 60, cy + rad + 20),
                          (cx + 80, cy + rad + 70), (cx - 80, cy + rad + 70)],
                         fill=(34, 26, 16))

        SCENES = {
            'The Great Gatsby': scene_gatsby,
            'Animal Farm': scene_animal_farm,
            'Of Mice and Men': scene_mice,
            'The Old Man and the Sea': scene_old_man,
            'Lord of the Flies': scene_flies,
            'The Turn of the Screw': scene_screw,
            'Frankenstein': scene_frankenstein,
            'The War of the Worlds': scene_war,
            'The Time Machine': scene_time,
        }

        for index, data in enumerate(NOVELS):
            novel = novels.get(data['title'])
            if novel is None:
                continue
            slug = ''.join(c.lower() if c.isalnum() else '-' for c in data['title'])
            slug = '-'.join(part for part in slug.split('-') if part)
            filename = 'covers/%02d-%s.jpg' % (index + 1, slug)
            # Regenerate when there is no cover, or when the existing cover is a
            # previous title-only placeholder we are replacing with a scene.
            if novel.cover and novel.cover.name != filename:
                continue
            scene = SCENES.get(data['title'])
            if scene is None:
                continue

            img = Image.new('RGB', (W, H))
            draw = ImageDraw.Draw(img)
            scene(img, draw)
            accent = self.COVER_THEMES[data['title']][3]

            # Bottom title plate for legibility.
            plate_top = int(H * 0.70)
            for y in range(plate_top, H):
                f = (y - plate_top) / (H - plate_top)
                draw.line([(0, y), (W, y)],
                          fill=(int(6 + 10 * f), int(8 + 10 * f), int(12 + 10 * f)))
            draw.line([(W * 0.22, plate_top + 22), (W * 0.78, plate_top + 22)],
                      fill=accent, width=2)
            # Title only (no author): pretend the uploader wrote it.
            title_font = _font(56)
            lines = _wrap(draw, data['title'], title_font, W - 120)
            line_h = title_font.size + 12
            total_h = line_h * len(lines)
            y = plate_top + (H - plate_top - total_h) / 2
            for ln in lines:
                w = draw.textlength(ln, font=title_font)
                draw.text(((W - w) / 2, y), ln, font=title_font, fill=(244, 240, 232))
                y += line_h

            path = Path(settings.MEDIA_ROOT) / filename
            img.save(path, 'JPEG', quality=88)
            if novel.cover.name != filename:
                novel.cover.name = filename
                novel.save(update_fields=['cover'])
            self.stdout.write('Created cover: %s' % filename)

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
        novel = novels['Lord of the Flies']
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
