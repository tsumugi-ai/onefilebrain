"""The real-world suite: changing facts from the public record.

Same memory model as the Lantern world, but every fact here is REAL and
verifiable: office holders, software releases, and reigning champions
that actually changed over time, each with a known supersession history
and a `source` note naming where a judge can verify it (the official
body's site). Facts are grouped into chains: one (entity, predicate)
whose value changed over time. `valid_from` is the date the value took
effect; a superseding fact closes its predecessor's window, exactly as
in the Lantern world.

Two recorder agents ran seven "recording sessions" (episodes): Scribe
recorded the baseline and the 2023/2024 changes; Herald recorded the
2025 changes; two later backfill sessions (we5, we6) filled in older
history, and a final archive pass (we7) completed the record. Episode
dates are the recording dates; fact dates are the effective dates.
Successive expansions (realworld_ext.py, realworld_ext2.py,
realworld_ext3.py) grow the suite to 583 facts in 225 chains and add
documented DEPENDS_ON relations between real facts (framework ->
runtime, product -> bundled OS, distribution -> kernel, framework ->
bundled browser engine, browser engine -> JavaScript engine).

No fact here is invented. Dates are effective dates as reported by the
cited source (inauguration / election / release / final dates).
"""

AGENTS = [
    {"id": "scribe", "name": "Scribe", "kind": "agent-harness-C (research recorder, model Z)"},
    {"id": "herald", "name": "Herald", "kind": "agent-harness-D (news monitor, model W)"},
]

EPISODES = [
    {"id": "we1", "n": 1, "date": "2023-01-10", "agent": "scribe",
     "title": "Baseline snapshot",
     "summary": "Office holders, software versions and reigning champions as they stood at the start of 2023, including their recent predecessors."},
    {"id": "we2", "n": 2, "date": "2023-12-15", "agent": "scribe",
     "title": "2023 changes recorded",
     "summary": "Changes that took effect during 2023: releases, elections of champions, and annual awards."},
    {"id": "we3", "n": 3, "date": "2024-12-20", "agent": "scribe",
     "title": "2024 changes recorded",
     "summary": "Changes that took effect during 2024."},
    {"id": "we4", "n": 4, "date": "2025-12-20", "agent": "herald",
     "title": "2025 changes recorded",
     "summary": "Changes that took effect during 2025, recorded by a different agent harness (Herald) from the same memory file."},
    {"id": "we5", "n": 5, "date": "2026-01-15", "agent": "herald",
     "title": "Deep archive backfill",
     "summary": "Older history backfilled from the public record in January 2026: long-running office holders, founders, and earlier releases that predate the baseline snapshot."},
    {"id": "we6", "n": 6, "date": "2026-06-15", "agent": "scribe",
     "title": "Archive backfill, second pass",
     "summary": "Remaining gaps in the record backfilled in June 2026: interim office holders, award winners and champions the first sessions missed."},
    {"id": "we7", "n": 7, "date": "2026-12-05", "agent": "herald",
     "title": "Final archive pass",
     "summary": "The record completed in December 2026: the remaining heads of government, chief executives, software ecosystems (including the Chromium -> V8 engine chain) and champions the earlier sessions never covered."},
]

PEOPLE = []
EPISODE_PEOPLE = {}
ARTIFACTS = []

# Chain spec:
#   (entity_id, entity_name, entity_kind, predicate, source,
#    [(value, effective_date, episode, reason_it_replaced_predecessor, statement), ...])
# The statement always contains the value verbatim, so the flat baseline
# sees the same information the graph does.
CHAINS = [
    ("uk", "United Kingdom", "country", "prime_minister", "UK Government (gov.uk)", [
        ("Liz Truss", "2022-09-06", "we1", None,
         "Liz Truss became Prime Minister of the United Kingdom on 6 September 2022, succeeding Boris Johnson."),
        ("Rishi Sunak", "2022-10-25", "we1",
         "Liz Truss resigned after 45 days in office, following the market turmoil over her government's mini-budget.",
         "Rishi Sunak became Prime Minister of the United Kingdom on 25 October 2022, succeeding Liz Truss."),
        ("Keir Starmer", "2024-07-05", "we3",
         "Labour won the 2024 general election and Rishi Sunak resigned as Prime Minister.",
         "Keir Starmer became Prime Minister of the United Kingdom on 5 July 2024, succeeding Rishi Sunak."),
    ]),
    ("japan", "Japan", "country", "prime_minister", "Prime Minister's Office of Japan (kantei.go.jp)", [
        ("Fumio Kishida", "2021-10-04", "we1", None,
         "Fumio Kishida became Prime Minister of Japan on 4 October 2021, succeeding Yoshihide Suga."),
        ("Shigeru Ishiba", "2024-10-01", "we3",
         "Fumio Kishida stepped down as LDP president; Shigeru Ishiba won the party leadership and was elected Prime Minister by the Diet.",
         "Shigeru Ishiba became Prime Minister of Japan on 1 October 2024, succeeding Fumio Kishida."),
        ("Sanae Takaichi", "2025-10-21", "we4",
         "Shigeru Ishiba resigned after successive election defeats; Sanae Takaichi won the LDP leadership and was elected by the Diet.",
         "Sanae Takaichi became Prime Minister of Japan on 21 October 2025, succeeding Shigeru Ishiba and becoming Japan's first female prime minister."),
    ]),
    ("us", "United States", "country", "president", "National Archives (archives.gov)", [
        ("Joe Biden", "2021-01-20", "we1", None,
         "Joe Biden was inaugurated as the 46th President of the United States on 20 January 2021, succeeding Donald Trump."),
        ("Donald Trump", "2025-01-20", "we4",
         "Donald Trump won the 2024 presidential election and was inaugurated for a second, non-consecutive term.",
         "Donald Trump was inaugurated as the 47th President of the United States on 20 January 2025, succeeding Joe Biden."),
    ]),
    ("vatican", "The Vatican / Holy See", "institution", "pope", "Holy See (vatican.va)", [
        ("Pope Francis", "2013-03-13", "we1", None,
         "Cardinal Jorge Mario Bergoglio was elected Pope Francis on 13 March 2013, succeeding Benedict XVI."),
        ("Pope Leo XIV", "2025-05-08", "we4",
         "Pope Francis died on 21 April 2025; the conclave elected Cardinal Robert Prevost, who took the name Leo XIV.",
         "Cardinal Robert Prevost was elected Pope Leo XIV on 8 May 2025, succeeding Pope Francis."),
    ]),
    ("uk-monarchy", "United Kingdom (monarchy)", "institution", "monarch", "The Royal Family (royal.uk)", [
        ("Queen Elizabeth II", "1952-02-06", "we1", None,
         "Queen Elizabeth II acceded to the throne on 6 February 1952, succeeding George VI."),
        ("King Charles III", "2022-09-08", "we1",
         "Queen Elizabeth II died on 8 September 2022, and her eldest son acceded to the throne immediately.",
         "King Charles III acceded to the throne on 8 September 2022, succeeding Queen Elizabeth II."),
    ]),
    ("germany", "Germany", "country", "chancellor", "German Federal Government (bundesregierung.de)", [
        ("Olaf Scholz", "2021-12-08", "we1", None,
         "Olaf Scholz was elected Chancellor of Germany by the Bundestag on 8 December 2021, succeeding Angela Merkel."),
        ("Friedrich Merz", "2025-05-06", "we4",
         "The CDU/CSU won the February 2025 federal election, and Friedrich Merz was elected Chancellor by the Bundestag.",
         "Friedrich Merz was elected Chancellor of Germany on 6 May 2025, succeeding Olaf Scholz."),
    ]),
    ("microsoft", "Microsoft", "company", "ceo", "Microsoft (microsoft.com)", [
        ("Steve Ballmer", "2000-01-13", "we1", None,
         "Steve Ballmer became CEO of Microsoft on 13 January 2000, succeeding Bill Gates."),
        ("Satya Nadella", "2014-02-04", "we1",
         "Steve Ballmer retired as CEO, and the board appointed Satya Nadella.",
         "Satya Nadella became CEO of Microsoft on 4 February 2014, succeeding Steve Ballmer."),
    ]),
    ("amazon", "Amazon", "company", "ceo", "Amazon (amazon.com)", [
        ("Jeff Bezos", "1994-07-05", "we1", None,
         "Jeff Bezos founded Amazon in July 1994 and served as its CEO from the founding."),
        ("Andy Jassy", "2021-07-05", "we1",
         "Jeff Bezos transitioned to Executive Chair, and Andy Jassy, formerly CEO of AWS, became CEO.",
         "Andy Jassy became CEO of Amazon on 5 July 2021, succeeding Jeff Bezos."),
    ]),
    ("google", "Google", "company", "ceo", "Google (blog.google)", [
        ("Larry Page", "2011-04-04", "we1", None,
         "Larry Page became CEO of Google again on 4 April 2011, succeeding Eric Schmidt."),
        ("Sundar Pichai", "2015-10-02", "we1",
         "In the Alphabet restructuring, Sundar Pichai became CEO of Google while Larry Page became CEO of the new parent company Alphabet.",
         "Sundar Pichai became CEO of Google on 2 October 2015, succeeding Larry Page."),
    ]),
    ("disney", "Disney", "company", "ceo", "The Walt Disney Company (thewaltdisneycompany.com)", [
        ("Bob Chapek", "2020-02-25", "we1", None,
         "Bob Chapek became CEO of Disney on 25 February 2020, succeeding Bob Iger."),
        ("Bob Iger", "2022-11-20", "we1",
         "Disney's board replaced Bob Chapek and brought Bob Iger back as CEO.",
         "Bob Iger became CEO of Disney again on 20 November 2022, succeeding Bob Chapek."),
    ]),
    ("apple", "Apple", "company", "ceo", "Apple (apple.com)", [
        ("Steve Jobs", "1997-09-16", "we1", None,
         "Steve Jobs became interim CEO of Apple in September 1997, on returning to the company he co-founded."),
        ("Tim Cook", "2011-08-24", "we1",
         "Steve Jobs resigned as CEO for health reasons, and the board appointed Tim Cook.",
         "Tim Cook became CEO of Apple on 24 August 2011, succeeding Steve Jobs."),
    ]),
    ("python", "Python (programming language)", "software", "latest_version", "Python Software Foundation (python.org)", [
        ("Python 3.11", "2022-10-24", "we1", None,
         "Python 3.11 was released on 24 October 2022 as the latest feature release of Python."),
        ("Python 3.12", "2023-10-02", "we2",
         "Annual release cadence: a new feature release of Python supersedes the previous one.",
         "Python 3.12 was released on 2 October 2023 as the latest feature release of Python."),
        ("Python 3.13", "2024-10-07", "we3",
         "Annual release cadence: a new feature release of Python supersedes the previous one.",
         "Python 3.13 was released on 7 October 2024 as the latest feature release of Python."),
        ("Python 3.14", "2025-10-07", "we4",
         "Annual release cadence: a new feature release of Python supersedes the previous one.",
         "Python 3.14 was released on 7 October 2025 as the latest feature release of Python."),
    ]),
    ("nodejs", "Node.js", "software", "current_lts", "Node.js project (nodejs.org)", [
        ("Node.js 18 LTS (Hydrogen)", "2022-10-25", "we1", None,
         "Node.js 18 LTS (Hydrogen) entered long-term support on 25 October 2022, becoming the current LTS line of Node.js."),
        ("Node.js 20 LTS (Iron)", "2023-10-24", "we2",
         "Node.js 20 entered LTS, replacing the 18 line as the current LTS release of Node.js.",
         "Node.js 20 LTS (Iron) entered long-term support on 24 October 2023, becoming the current LTS line of Node.js."),
        ("Node.js 22 LTS (Jod)", "2024-10-29", "we3",
         "Node.js 22 entered LTS, replacing the 20 line as the current LTS release of Node.js.",
         "Node.js 22 LTS (Jod) entered long-term support on 29 October 2024, becoming the current LTS line of Node.js."),
        ("Node.js 24 LTS (Krypton)", "2025-10-28", "we4",
         "Node.js 24 entered LTS, replacing the 22 line as the current LTS release of Node.js.",
         "Node.js 24 LTS (Krypton) entered long-term support on 28 October 2025, becoming the current LTS line of Node.js."),
    ]),
    ("ubuntu", "Ubuntu", "software", "current_lts", "Canonical (ubuntu.com)", [
        ("Ubuntu 20.04 LTS (Focal Fossa)", "2020-04-23", "we1", None,
         "Ubuntu 20.04 LTS (Focal Fossa) was released on 23 April 2020 as the current long-term-support release of Ubuntu."),
        ("Ubuntu 22.04 LTS (Jammy Jellyfish)", "2022-04-21", "we1",
         "Biennial LTS cadence: the 22.04 LTS release of Ubuntu superseded 20.04 LTS.",
         "Ubuntu 22.04 LTS (Jammy Jellyfish) was released on 21 April 2022 as the current long-term-support release of Ubuntu."),
        ("Ubuntu 24.04 LTS (Noble Numbat)", "2024-04-25", "we3",
         "Biennial LTS cadence: the 24.04 LTS release of Ubuntu superseded 22.04 LTS.",
         "Ubuntu 24.04 LTS (Noble Numbat) was released on 25 April 2024 as the current long-term-support release of Ubuntu."),
    ]),
    ("android", "Android", "software", "latest_version", "Android Developers (developer.android.com)", [
        ("Android 13", "2022-08-15", "we1", None,
         "Android 13 was released on 15 August 2022 as the latest version of Android."),
        ("Android 14", "2023-10-04", "we2",
         "Annual platform release: Android 14 superseded Android 13.",
         "Android 14 was released on 4 October 2023 as the latest version of Android."),
        ("Android 15", "2024-10-15", "we3",
         "Annual platform release: Android 15 superseded Android 14.",
         "Android 15 was released on 15 October 2024 as the latest version of Android."),
        ("Android 16", "2025-06-10", "we4",
         "Annual platform release: Android 16 superseded Android 15.",
         "Android 16 was released on 10 June 2025 as the latest version of Android."),
    ]),
    ("ios", "iOS", "software", "latest_version", "Apple (apple.com)", [
        ("iOS 16", "2022-09-12", "we1", None,
         "iOS 16 was released on 12 September 2022 as the latest version of iOS."),
        ("iOS 17", "2023-09-18", "we2",
         "Annual release: iOS 17 superseded iOS 16.",
         "iOS 17 was released on 18 September 2023 as the latest version of iOS."),
        ("iOS 18", "2024-09-16", "we3",
         "Annual release: iOS 18 superseded iOS 17.",
         "iOS 18 was released on 16 September 2024 as the latest version of iOS."),
        ("iOS 26", "2025-09-15", "we4",
         "Apple renumbered its operating systems by year: iOS 26 succeeded iOS 18, and there was no iOS 19.",
         "iOS 26 was released on 15 September 2025 as the latest version of iOS."),
    ]),
    ("iphone", "iPhone (flagship model)", "product", "flagship_model", "Apple (apple.com)", [
        ("iPhone 14 Pro", "2022-09-16", "we1", None,
         "The iPhone 14 Pro was released on 16 September 2022 as Apple's flagship iPhone."),
        ("iPhone 15 Pro", "2023-09-22", "we2",
         "Apple's annual flagship refresh: the iPhone 15 Pro succeeded the iPhone 14 Pro.",
         "The iPhone 15 Pro was released on 22 September 2023 as Apple's flagship iPhone."),
        ("iPhone 16 Pro", "2024-09-20", "we3",
         "Apple's annual flagship refresh: the iPhone 16 Pro succeeded the iPhone 15 Pro.",
         "The iPhone 16 Pro was released on 20 September 2024 as Apple's flagship iPhone."),
        ("iPhone 17 Pro", "2025-09-19", "we4",
         "Apple's annual flagship refresh: the iPhone 17 Pro succeeded the iPhone 16 Pro.",
         "The iPhone 17 Pro was released on 19 September 2025 as Apple's flagship iPhone."),
    ]),
    ("fifa-world-cup", "FIFA World Cup", "competition", "reigning_champion", "FIFA (fifa.com)", [
        ("France", "2018-07-15", "we1", None,
         "France won the 2018 FIFA World Cup, beating Croatia in the final on 15 July 2018."),
        ("Argentina", "2022-12-18", "we1",
         "Argentina beat France on penalties in the 2022 FIFA World Cup final in Qatar.",
         "Argentina won the 2022 FIFA World Cup, beating France on penalties in the final on 18 December 2022."),
    ]),
    ("nba", "NBA", "competition", "reigning_champion", "NBA (nba.com)", [
        ("Denver Nuggets", "2023-06-12", "we2", None,
         "The Denver Nuggets won the 2023 NBA championship, beating the Miami Heat in the Finals on 12 June 2023."),
        ("Boston Celtics", "2024-06-17", "we3",
         "The Boston Celtics beat the Dallas Mavericks in the 2024 NBA Finals.",
         "The Boston Celtics won the 2024 NBA championship, beating the Dallas Mavericks in the Finals on 17 June 2024."),
        ("Oklahoma City Thunder", "2025-06-22", "we4",
         "The Oklahoma City Thunder beat the Indiana Pacers in seven games in the 2025 NBA Finals.",
         "The Oklahoma City Thunder won the 2025 NBA championship, beating the Indiana Pacers in the Finals on 22 June 2025."),
    ]),
    ("ucl", "UEFA Champions League", "competition", "reigning_champion", "UEFA (uefa.com)", [
        ("Real Madrid", "2022-05-28", "we1", None,
         "Real Madrid won the 2022 UEFA Champions League, beating Liverpool in the final on 28 May 2022."),
        ("Manchester City", "2023-06-10", "we2",
         "Manchester City beat Inter in the 2023 Champions League final to win their first European Cup.",
         "Manchester City won the 2023 UEFA Champions League, beating Inter in the final on 10 June 2023."),
        ("Real Madrid", "2024-06-01", "we3",
         "Real Madrid beat Borussia Dortmund in the 2024 Champions League final.",
         "Real Madrid won the 2024 UEFA Champions League, beating Borussia Dortmund in the final on 1 June 2024."),
        ("Paris Saint-Germain", "2025-05-31", "we4",
         "Paris Saint-Germain beat Inter 5-0 in the 2025 Champions League final to win their first European Cup.",
         "Paris Saint-Germain won the 2025 UEFA Champions League, beating Inter in the final on 31 May 2025."),
    ]),
    ("f1", "Formula One", "competition", "world_champion", "FIA (fia.com)", [
        ("Max Verstappen", "2021-12-12", "we1", None,
         "Max Verstappen won the 2021 Formula One World Drivers' Championship at the Abu Dhabi Grand Prix on 12 December 2021, and went on to win the 2022, 2023 and 2024 titles as well."),
        ("Lando Norris", "2025-12-07", "we4",
         "Lando Norris clinched the 2025 title at the season finale in Abu Dhabi, ending Verstappen's run of four consecutive championships.",
         "Lando Norris won the 2025 Formula One World Drivers' Championship at the Abu Dhabi Grand Prix on 7 December 2025."),
    ]),
    ("chess", "World Chess Championship", "competition", "world_champion", "FIDE (fide.com)", [
        ("Magnus Carlsen", "2013-11-22", "we1", None,
         "Magnus Carlsen became World Chess Champion on 22 November 2013, beating Viswanathan Anand."),
        ("Ding Liren", "2023-04-30", "we2",
         "Magnus Carlsen declined to defend his title; Ding Liren beat Ian Nepomniachtchi in the 2023 championship match.",
         "Ding Liren became World Chess Champion on 30 April 2023, beating Ian Nepomniachtchi in tiebreaks."),
        ("Gukesh Dommaraju", "2024-12-12", "we3",
         "Gukesh Dommaraju beat Ding Liren in the 2024 World Championship match, becoming the youngest undisputed world champion.",
         "Gukesh Dommaraju became World Chess Champion on 12 December 2024, beating Ding Liren."),
    ]),
    ("academy-awards", "Academy Awards", "award", "best_picture", "Academy of Motion Picture Arts and Sciences (oscars.org)", [
        ("Everything Everywhere All at Once", "2023-03-12", "we2", None,
         "Everything Everywhere All at Once won Best Picture at the 95th Academy Awards on 12 March 2023."),
        ("Oppenheimer", "2024-03-10", "we3",
         "Oppenheimer won Best Picture at the 96th Academy Awards.",
         "Oppenheimer won Best Picture at the 96th Academy Awards on 10 March 2024."),
        ("Anora", "2025-03-02", "we4",
         "Anora won Best Picture at the 97th Academy Awards.",
         "Anora won Best Picture at the 97th Academy Awards on 2 March 2025."),
    ]),
    ("nobel-peace", "Nobel Peace Prize", "award", "latest_laureate", "The Nobel Prize (nobelprize.org)", [
        ("Narges Mohammadi", "2023-10-06", "we2", None,
         "The 2023 Nobel Peace Prize was awarded to Narges Mohammadi, announced on 6 October 2023."),
        ("Nihon Hidankyo", "2024-10-11", "we3",
         "The prize is awarded annually; the 2024 Nobel Peace Prize went to the Japanese atomic-bomb survivors' organisation Nihon Hidankyo.",
         "The 2024 Nobel Peace Prize was awarded to Nihon Hidankyo, announced on 11 October 2024."),
        ("María Corina Machado", "2025-10-10", "we4",
         "The prize is awarded annually; the 2025 Nobel Peace Prize went to María Corina Machado.",
         "The 2025 Nobel Peace Prize was awarded to María Corina Machado, announced on 10 October 2025."),
    ]),
    ("time-magazine", "TIME Person of the Year", "award", "person_of_the_year", "TIME (time.com)", [
        ("Volodymyr Zelenskyy", "2022-12-07", "we1", None,
         "TIME named Volodymyr Zelenskyy its Person of the Year for 2022, announced on 7 December 2022."),
        ("Taylor Swift", "2023-12-06", "we2",
         "TIME's annual selection: Taylor Swift was named Person of the Year for 2023.",
         "TIME named Taylor Swift its Person of the Year for 2023, announced on 6 December 2023."),
        ("Donald Trump", "2024-12-12", "we3",
         "TIME's annual selection: Donald Trump was named Person of the Year for 2024.",
         "TIME named Donald Trump its Person of the Year for 2024, announced on 12 December 2024."),
        ("The Architects of AI", "2025-12-11", "we4",
         "TIME's annual selection: the award for 2025 went collectively to the Architects of AI.",
         "TIME named The Architects of AI its Person of the Year for 2025, announced on 11 December 2025."),
    ]),
    ("tour-de-france", "Tour de France", "competition", "latest_winner", "Tour de France (letour.fr)", [
        ("Jonas Vingegaard", "2023-07-23", "we2", None,
         "Jonas Vingegaard won the 2023 Tour de France, finishing in Paris on 23 July 2023."),
        ("Tadej Pogačar", "2024-07-21", "we3",
         "Tadej Pogačar won the 2024 Tour de France, his third title.",
         "Tadej Pogačar won the 2024 Tour de France, finishing in Nice on 21 July 2024."),
    ]),
    ("wimbledon", "Wimbledon (gentlemen's singles)", "competition", "reigning_champion", "The Championships, Wimbledon (wimbledon.com)", [
        ("Novak Djokovic", "2022-07-10", "we1", None,
         "Novak Djokovic won the Wimbledon gentlemen's singles title on 10 July 2022, beating Nick Kyrgios."),
        ("Carlos Alcaraz", "2023-07-16", "we2",
         "Carlos Alcaraz beat Novak Djokovic in the 2023 Wimbledon final, ending Djokovic's reign as champion.",
         "Carlos Alcaraz won the Wimbledon gentlemen's singles title on 16 July 2023, beating Novak Djokovic."),
        ("Jannik Sinner", "2025-07-13", "we4",
         "Jannik Sinner beat Carlos Alcaraz in the 2025 Wimbledon final; Alcaraz had won the title in 2023 and 2024.",
         "Jannik Sinner won the Wimbledon gentlemen's singles title on 13 July 2025, beating Carlos Alcaraz."),
    ]),
    ("mlb", "MLB World Series", "competition", "world_series_champion", "Major League Baseball (mlb.com)", [
        ("Houston Astros", "2022-11-05", "we1", None,
         "The Houston Astros won the 2022 World Series, beating the Philadelphia Phillies on 5 November 2022."),
        ("Texas Rangers", "2023-11-01", "we2",
         "The Texas Rangers beat the Arizona Diamondbacks in the 2023 World Series, the franchise's first title.",
         "The Texas Rangers won the 2023 World Series, beating the Arizona Diamondbacks on 1 November 2023."),
        ("Los Angeles Dodgers", "2024-10-30", "we3",
         "The Los Angeles Dodgers beat the New York Yankees in the 2024 World Series.",
         "The Los Angeles Dodgers won the 2024 World Series, beating the New York Yankees on 30 October 2024."),
    ]),
    ("premier-league", "Premier League", "competition", "reigning_champion", "Premier League (premierleague.com)", [
        ("Manchester City", "2023-05-20", "we2", None,
         "Manchester City were confirmed as 2022-23 Premier League champions on 20 May 2023."),
        ("Liverpool", "2025-04-27", "we4",
         "Liverpool clinched the 2024-25 Premier League title in April 2025; Manchester City had won the previous four titles (2021-2024).",
         "Liverpool were confirmed as 2024-25 Premier League champions on 27 April 2025."),
    ]),
]

# Expansions live in realworld_ext.py, realworld_ext2.py and
# realworld_ext3.py under the same contract (real facts, source notes,
# verbatim values). They are appended after the original 29 chains so
# the original fact ids (r01..r81) are unchanged; new facts continue
# from r82.
from .realworld_ext import EXT_CHAINS, DEPENDENCIES
from .realworld_ext2 import EXT2_CHAINS, DEPENDENCIES2
from .realworld_ext3 import EXT3_CHAINS, DEPENDENCIES3

CHAINS = CHAINS + EXT_CHAINS + EXT2_CHAINS + EXT3_CHAINS
DEPENDENCIES = DEPENDENCIES + DEPENDENCIES2 + DEPENDENCIES3

ENTITIES = [
    {"id": c[0], "name": c[1], "kind": c[2]} for c in CHAINS
]

FACTS = []
_n = 0
for entity_id, _name, _kind, predicate, source, entries in CHAINS:
    prev_id = None
    for value, date, episode, reason, statement in entries:
        _n += 1
        fid = f"r{_n:02d}"
        FACTS.append({
            "id": fid, "episode": episode, "date": date, "kind": "fact",
            "entity": entity_id, "predicate": predicate, "value": value,
            "statement": statement, "decided_by": None, "depends_on": [],
            "supersedes": prev_id, "reason": reason, "source": source,
        })
        prev_id = fid

# Resolve the documented dependency relations declared in
# realworld_ext.DEPENDENCIES ((entity, value) refs) into fact ids.
_BY_REF = {}
for _f in FACTS:
    _BY_REF.setdefault((_f["entity"], _f["value"]), []).append(_f)
for _dependent_ref, _dep_refs in DEPENDENCIES:
    _dependent = _BY_REF[_dependent_ref][0]
    for _ref in _dep_refs:
        _candidates = [c for c in _BY_REF[_ref] if c["id"] != _dependent["id"]]
        _dependent["depends_on"].append(_candidates[0]["id"])


def valid_to_map():
    """fact id -> date it stopped being valid (the date of its superseder)."""
    out = {}
    for f in FACTS:
        if f["supersedes"]:
            out[f["supersedes"]] = f["date"]
    return out


def chain(entity, predicate):
    """The facts of one chain, in chronological order."""
    return [f for f in FACTS if f["entity"] == entity and f["predicate"] == predicate]
