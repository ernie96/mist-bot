# Uncle Farmer user guide

A farming bot for Mist World. It needs NVDA set as the game's default speech.

## What it does

Uncle Farmer walks your character to a farming map, fights the monsters there, drinks potions when
HP gets low, and stops by itself when a rule you set is reached (time, kills, potions running low).
It reads the game directly, so it knows exact positions, HP, your bag and every monster around you.
It works with the game in the background, and it needs no drivers and no virtual machine.

Important events are spoken through NVDA. The box "Speak important events with NVDA" (File,
Settings, Speech and language) is about what a bot reports while it runs. Answers to what you do
yourself (Pause, Stop, Mute, "Select a game first") are always spoken.

## Installing

1. Put UncleFarmer.exe in a folder of its own, for example in your Documents. Your settings,
   plans and logs will be kept beside it. Started from a temporary folder, such as the one Windows
   uses when you open it from inside a zip, Uncle Farmer says so and closes: move the exe first, with
   its settings.json and its profiles, plans and scripts folders if you already used it there. Started
   from a folder it can't write in, it says so and goes on.
2. Start **UncleFarmer.exe**. The first time, it offers to open Settings.
3. In Settings, Game tab, choose your Mist World folder (the one with mw.exe), or start the game
   first and press **Find the running game** (with two games open, it offers the one that already
   has the agent). Press **Install**. (Once the agent is installed, Uncle Farmer finds the game
   folder by itself, even if the setting is lost.)
4. Restart Mist World. That's all.

The installer adds one line to the game's file mw.exe.vmoptions and keeps a copy of the original
as mw.exe.vmoptions.bak-unclefarmer. **Remove**, in the same place, takes the line out again. If you
move the Uncle Farmer folder, install the agent again so the line points to the new place.

Install and Remove change the game's settings at once: Cancel in Settings doesn't undo them. If that
file is read-only, or another program has it open, the message names the file. Install is greyed out
when the agent file is missing from Uncle Farmer's agent folder, and the status says so: a line that
points at a missing file stops the game from starting. If the game's settings already hold such a
line, Uncle Farmer offers to remove it when it starts.

**When the agent needs installing again**, Uncle Farmer says so when it starts, and why: another
tool removed it from the game's settings, the game loads another Uncle Farmer's agent (an older
copy, or this one before it moved), or a game that is open started without this version's agent.
Press **OK**: Uncle Farmer closes the Mist World windows that run from the game folder in Settings
and installs the agent again. A game of another copy of Mist World stays open. A game that can't be
asked to close itself (it has no agent yet, or doesn't answer within 3 seconds) is ended at once.
Then start the game: a game loads the agent only as it starts. Cancel leaves everything as it is.
Pressing Install in Settings while games are open offers the same, except while a bot is running:
then the agent is installed but no game is closed, and you close and start the games yourself.

## The main window

The main window has three tabs (Ctrl+1, Ctrl+2, Ctrl+3):

- **Bot:** your games, the plan to run, Start and Stop, and live status: what the bot is doing,
  where, HP, MP, your pet's HP and MP, the players near you (with how many steps away), the bag,
  the drop time and this run's kills.
- **Plans:** your plans and scripts, with a summary of the selected one.
- **Log:** everything the bot did, or only the important events.

Each game in the Games list has its own menu: select it and press the Applications key or Shift+F10,
or right-click it. It holds the Tools, Character and Run submenus described below, and Force-close
this game. An entry that can't be used right now, such as a job while that game's bot runs, is
greyed out.

On the Plans tab, New plan and New script are buttons. Everything else for the selected plan or
script is in its menu: Run selected, Edit, Duplicate, Export, Delete, New plan, New script and
Import. Enter edits it and Delete deletes it, after a question. In the Log tab, select text and
choose Copy selection from the log's menu to copy it.

The menu bar has:

- **File:** Settings, Keyboard shortcuts, the log and results folders, and Exit.
- **View:** the three tabs.
- **Game:** mute and unmute this game or every game, select the next or the previous game, speak the
  selected game's status, bring it to the front, Force-close this game, and Open another game
  window.
- **Messages:** Private messages, Chat, and Let everyone get replies again.
- **Plans:** New plan, New script, Edit, Duplicate, Delete, and Import or export plans.
- **Help:** the guides, keyboard shortcuts, script commands, commands for trusted players, Check
  for updates, contact, the Telegram updates channel, Donate, and About.

**Tools**, **Character** and **Run** are not on the menu bar. They are submenus of each game's own
menu in the Games list (select the game, then the Applications key or Shift+F10):

- **Tools:** Gem Maker, Gem Breaker, Potion Maker, Craft equipment, Equipment Enhancer, Daily
  chores, Gathering, Dungeons, XP loser, Market searcher and buyer, Buy collection items, Arnebia
  transfer, Hunting bounties, Construction scanner, Sound Silencer, Keyboard Manager, and the jobs
  that run at once: Sell the collection now, Sell shards now, Clean the bag now, Store items now,
  Restock now and Update shard prices.
- **Character:** Settings, Bag and supplies, Scan now, Another character, and Export or Import
  character settings.
- **Run:** Start, Stop, Pause or go on, Stop every bot, Walk to a dungeon or map, Schedules,
  Autopilot, Character chain, Disabled items, Results and Speak the results.

Their keys (F5, F6, Ctrl+G, Ctrl+P, Ctrl+B and the rest) work from the main window without opening
the menu. Where this guide says Tools, Character or Run, it means these submenus.

Entries that can't be used right now are greyed out: Start while the selected game's bot runs, or
Duplicate when a script, not a plan, is selected.

A script whose first line is `login <character>` starts in that character's game, whichever game is
selected, and Start works for it with no game open. Uncle Farmer opens a game if it has to, and starts
the script once the character is in. If another character of that account is in a game on the same
server, it asks Yes or No first, since logging in would put that one out. Stop, or the Pause key
pressed again where you pressed it, cancels the wait.

Help, Quick guide (F1) explains everything step by step, and Help, Keyboard shortcuts lists every
key. The **Pause** key starts and stops the bot from anywhere, including while you are playing.
To hold a run without ending it, use the **Pause** button on the Bot tab (or F6): the bot lets go of
every key and your own Shift, Ctrl and Alt work in the game again, so you can play by hand. **Go
on** (the same button, or F6 again) carries on where it stopped.

The kill count is the game's own: every monster that dies with one of your hits on it counts,
including the ones your area skills kill and the ones another player finishes.

Once an hour while farming, the log says where the time went: searching, walking to monsters,
selecting, fighting, resting, town trips. Few kills an hour with a lot of searching means the spot
is crowded, or its movement setting suits it badly.

The Pause key starts or stops the bot from anywhere, even while you play. It and every other key
can be changed (see "Keyboard shortcuts").

### Closing a game that no longer answers

In the Games list, Delete asks "Are you sure you want to close this game by force?", and the answer
is No unless you choose Yes. Shift+Delete closes the selected game at once, without asking.
Force-close this game, in the game's menu and in the Game menu, asks the same question as Delete.
All three end the game's program, as End task in Task Manager does. (These keys, the ones under
"Editing lists" and "Disabled items" are new and not tested in the game yet.)

Uncle Farmer then says "Game closed by force" and the character's name, and "Stopping" if a bot was
running there. That run is not opened again by itself and its place isn't kept. A character chain or
an arnebia transfer that was using the game ends and says so, and a scheduled run is written in its
history as stopped. The other games aren't touched. If the game can't be closed, a message says so
and its bot keeps running.

### Editing lists

Every list you edit has the same keys: the plans and scripts, a plan's farming spots, the Before and
After farming lists, the schedules, the character chain, the disabled items, the supplies and the
bag's lists, the Sound Silencer, the lists of Gathering, Daily chores and Craft equipment, the chat
filters, the Keyboard Manager's bindings, the market's items, the keys the bot presses and the
keyboard shortcuts.

- Enter (or a double click) does what the list is for, usually editing the selected entry. In the
  Sound Silencer it moves the sound to the other list, in the market it searches for the item, in
  Gathering it renames the place, and in Disabled items it enables the item again.
- Delete removes the entry. It asks first where the removal is saved at once (plans and scripts,
  schedules, the market's My list). In the other lists nothing is kept until you save the window.
- F2 renames, where an entry has a name to change.
- Ctrl+N adds an entry.
- Alt+Up and Alt+Down move the entry up or down. In the bag's lists and the Sound Silencer, Alt+Left
  and Alt+Right move it to the list beside it.
- Ctrl+Space turns the entry on or off, where it has that choice. Space alone ticks a check box in a
  list of check boxes.
- The Applications key or Shift+F10 opens a menu with every action of the list and its key.

A key that can't be used right now says so, for example "Move up can't be used now.", and changes
nothing. A removal, a move or a switch is said when it is done: "Removed: ...", "Moved to place 2 of
4: ...", "Turned off: ...". Enter with nothing selected is left to the window, and in most windows
it presses Save. The keys of the main window's menus stay as they were, such as Ctrl+N for a new
plan on the Plans tab.

### Disabled items

Before you delete a plan, a script or a keyboard profile, Uncle Farmer looks for what still names
it: schedules, rows of the character chain, a character's Autopilot day, and steps of the Before
farming and After farming lists. If there is any, the question lists it, and the answer is No unless
you choose Yes. What named the deleted item is then disabled, not deleted, so it doesn't fail in the
night. A box says what was disabled, and the log has a line for each.

- A schedule is turned off, with its time, days and history kept.
- A row of the character chain is left out, before anyone is logged out for it.
- An Autopilot day that runs the plan loses its daily start. A day already written as a script has
  its own copy of the plan and keeps running.
- A step of a Before or After farming list is turned off. If its Must succeed box was ticked, it no
  longer stops the run.
- A script that names a deleted keyboard profile is never changed. It stops at that line, as before.

**Run, Disabled items** lists them, one sentence each, such as "Disabled: the schedule of Hero,
every day at 06:30 - plan Night was deleted. Repair it in Run, Schedules." Uncle Farmer also says
how many there are when it starts. The list's menu has:

- Enable again (Enter), when what it named is there again.
- Choose another, to name another plan, script or keyboard profile and enable the item.
- Open where it is set, to repair it in its own window.
- Keep disabled (Delete), which leaves it off and stops listing it, after a question. A chain row
  and an Autopilot day have no switch of their own, so this is greyed out for them: change or remove
  the row, or choose something else for the day.

Making the plan, script or profile again with exactly the same name, capital letters included,
enables what its deletion had disabled, and says so. It never turns on something you had turned off.
A schedule then counts from that moment, and a "once" schedule whose day has passed stays disabled.
Choosing another plan in the disabled item's own window also repairs it. Changing only its time or
delay doesn't.

A second group in the list shows what is still on but names something that isn't there, left by an
older version or by a file deleted by hand. Nothing is changed for those until you choose another.

Saving a plan or a script under a new name is different: the schedules, chain rows, Autopilot days
and list steps that named the old one follow the new name, and one message says which. A run that is
already going finishes its plan, but its After farming list can still fail on a script deleted
meanwhile.

### Logs

Everything the bot did is also written to the program's `logs` folder. Each character has a log of
its own there, `chars\<server>\<class>\<character id>\<name>.log`, started once the game tells the
bot who the character is. What isn't about one character goes to a file for each day, and so do a
character's lines when its own file can't be written or its server or class can't be read. When a
run crashes, the error is at the end of that character's log (look for `ERROR`), or in `errors.log`
when it can't go there.

Settings, Logging chooses how much goes into these files and how big they may grow. A file that
reaches the limit is kept as `name.1`, the older ones move up a number and the oldest is removed.
The files of past days and the folders of characters you no longer play stay until you delete them.
The Log tab always shows the run's lines whatever is chosen there. When something small fails and
the bot goes on without it (reading a map, scanning, saving a note), the day's log has a line
"carried on after ... failed" for each kind of failure.

Two more files there say how Uncle Farmer itself started and closed. `bootup.log` has a block for
each start: settings, language, the window, the hotkeys, the update check and the agent, each
"started" and then "done" or "FAILED" with the error, and an END line: "ready", or the step it
failed at. `app\teardown.log` does the same for each close: stopping the bots (one that doesn't end
within 5 seconds is noted), the message and chat readers, the hotkeys and the timer, then "closed".
If Uncle Farmer won't open, or hangs while closing, these two files say where. They are written
whatever Settings, Logging says, as `errors.log` is, and rotate the same way.

The updater writes to `updater\updater.log`, also whatever Settings, Logging says.

### The game's numbers the bot has seen

The game names everything by a number: each item, monster, skill and talent. Uncle Farmer is moving to these numbers, which don't change with the game's language, instead of the names. The game keeps no list of them, so the bot notes the ones it sees while it works in `profiles\_learned_ids.json`: an item's number and English name (a shop's also gives its price and description), a monster's number, name, maps and most HP, and skill, profession and talent numbers with their class.

Nothing about you is in it: no character, no player, no pet's name, no chat, no position. It stays on your PC; nothing is sent. If you send it to the developers (in a GitHub issue or the players' group, for example), its numbers go into the table that comes with the bot, so every player's bot knows them.

### The NPCs the bot has talked to

An NPC's name depends on the game's language pack, its place and its menu's service number don't. Each time the bot talks to an NPC, which it still finds by its name, it notes in `profiles\_learned_npc_checks.json` whether the place and the number would have given the same one: the NPC, its map and cell, the numbers, the game's language and the server. No player, no character and no menu text is in it, and nothing is sent. Sent to the developers, it shows where the names can be done without.

## Plans

A plan answers three questions, one tab each.

### Where to farm

One or more farming spots (map, movement, which monsters). With one spot it farms there until the
plan stops. With several it goes round them in turn, or through them once; each spot then says how
long before moving on.

Movement: wander at random, or walk a patrol loop. The short loop is the quickest lap that still
passes within 40 steps of nearly every spot, and the best choice in mazes such as turkey cave. On
any loop the bot goes after monsters within 40 walking steps and leaves the rest until the lap
brings it near them.

"My own points, in order, round and round" goes round up to 10 points you choose. Stand where a
point should be and press "Add where I stand", or type them in the Patrol points box as `x,y`,
separated by semicolons. The bot goes to each in turn, fighting what comes near, then starts again.

**No-go circles** (same tab) keep the bot out of parts of the map: no monster inside one is looked
for, and the patrol never heads into one. A monster that attacks from inside is still fought. Stand
in the middle, set "Radius of a new circle" and press "Add a circle around me", or type them as
`x,y,radius`, separated by semicolons.

"Area around me", "Add where I stand" and "Add a circle around me" read where the character stands,
so they work only while it is on the spot's own map. On another map the editor says where the
character is and changes nothing. If no map has monsters for your level, "Only maps for my level"
says so and leaves the list as it was.

**Sharing the day's drop time between spots.** A spot's minutes count from when it began, so a
restart starts them again. To split the day between maps (three hours on Underwater World, the rest
on Margit Rainforest), tick "A share of the day's drop time (kept across restarts)" on the first
spot's Farming tab and set "Minutes of drop time on this spot" to 180. The share counts on the
game's 7-hour drop time: the first spot farms until 4 hours are left, the next gets the rest, and a
restart after two hours farms only the first spot's last hour. Not tested in the game yet.

**Zones**

On the Monsters tab, **Stay away from elite zones** keeps the bot out of the parts of the map where elites live, and **Always stay away from boss zones** out of the part where its boss may appear. Without the second box, the bot farms that part while no boss is around (see "Avoiding field bosses").

### When to stop

A time limit, a clock time, a kill count, an item running low. The drop time, the next level coming
close (if you ask for it), a full bag, the death number you set, broken gear and the last potion
used up stop it by themselves (character settings), and so does the daily stop time (File, Settings,
Farming day). A plan can set its own drop time to save, or stop before the next level, in place of
the character's setting.

### Where to end

Back where you started the bot (the default; if monsters spawn there, the nearest map without
them), a place you choose (or "where I stand now", or a city square), home with the hearthstone,
the nearest map without monsters, or where it is. Every end goes there.

Two boxes decide how a run ends on a map without monsters. "End on a map without monsters when the
run began in a dungeon, at an unread place or where monsters spawn" (Advanced, Travel, ticked) is
for a run that should go back to its start: unticked, it stays where it is and says so. It never
changes an end you chose yourself. "To end on a map without monsters, go home with the hearthstone
first" (Character, Settings, Travel and pets, unticked) uses the hearthstone to get there; unticked,
or without a hearthstone, the bot walks. That box was ticked before version 1.0.21 and has been
unticked once in every saved character, so tick it again if you want the hearthstone there. When the way back to the start failed it walks too. The end
"home with the hearthstone" doesn't depend on either box.

A job from the Tools menu that didn't move your character, such as Clean the bag now, leaves it where
it is when its end is where it started, even among monsters.

Plans made with older versions open in the new form by themselves: a single step's minutes become
the plan's time limit, and they end back where the run started.

## The farming day

The game's drop time resets at 00:00 GMT (05:00 in Pakistan). Farming past that spends the next
day's drop time, so every run stops at a set time of your computer's clock, whatever the plan says
and whatever the bot is doing, and ends where its plan says. No run starts between that time and the
reset. The time is in File, Settings, Farming day; by default it is the reset minus 10 minutes
(04:50 in Pakistan), to leave time to get away from the monsters.

Only killing monsters on public maps spends drop time, so the daily stop is only for runs that farm
public maps (a plan, or a script with a `farm` line). The Dungeons tool, a script that only runs
dungeons or gathers, and the Tools menu run at any hour. Inside a dungeon, the daily stop waits
until the game moves the character out.

When the stop time comes during a trip, a sale, a restock, the secret room or a step of the Before
farming list, that step ends and then the run ends, without farming on. Once the run is ending, the
stop cuts nothing short, so a sale in the After farming list finishes. A step there that farms is
held to the stop time.

**Sleep:** while a run, a character chain, an arnebia transfer or a wait is going on, while a lost run waits to carry on, and while a schedule has a time ahead of it, Uncle Farmer asks Windows not to put the computer to sleep. The screen can still turn off, and you can still put the computer to sleep yourself. Once nothing is left, Windows sleeps as usual. To turn this off, untick **Keep the computer awake while the bot works or a schedule waits** in **File → Settings → Farming day**.

### Autopilot: the whole day in one window

**Run → Autopilot: the whole day** (Ctrl+Shift+A) shows the logged-in character's day together:

1. the **Before farming** list (for example the day's chores, a cave, restocking), top to bottom;
2. the farming, until the plan ends or the daily stopping time;
3. the **After farming** list (for example selling shards, storing items, the Gem Maker), when the farming ended by itself.

The two lists are the same ones as **Character settings → Triggers**: change them in either place. Three choices decide how the day goes:

- **Farm with:** the character's plan (chosen under **Plan**), or the best map for the character's level. The best map is chosen when the day starts, from field maps whose monsters are 9 levels below to 5 above the character, so it follows the character as it levels up. The bot knows the monster levels of only some fields, from about level 25 to 95. For a character outside that, it stops and says "no farming map fits level N": choose a plan instead.
- **Run the day as:** the Triggers lists around the farming, or one script of the day. The script is written from the lists and the farming the first time; after that it is yours to read, change or schedule from the Plans tab, and **Write the script of the day now** writes it again from the window. Steps that farm (a cave) are left out of its After part, since the day's farming may be over by then.
- **Start:** only when you press **Start the day**, or every day at the time you write (HH:MM, this computer's clock). The daily start is an ordinary schedule in **Run → Schedules**; choosing "Only when I press Start" again takes it away.

**Save** keeps the choices; **Start the day** saves them and starts the day on that character's game now.

If the day's plan was deleted, the day is disabled (see "Disabled items"). The window says so, and
the Plan list starts on "(choose a plan: ... was deleted)" and never on another plan. Save needs a
plan or the best map, and then turns the daily start on again.

### Character chain: several characters in one game

**Run → Character chain** (Ctrl+Shift+C) lists characters that run one after the other in the same
game, in order. For each one you choose what it does: one of your plans, its Autopilot day (its
Before farming list, its farming and its After farming list, as Run, Autopilot has it), or
Gathering. A Gathering row uses that character's own Tools, Gathering settings and the skill it has
learned. It can run after the daily stop, and is not done again for drop time left over. Change...
(or Enter in the list) changes what a character does and keeps its place. Only characters whose
account the bot knows can be added: log in to each one once by hand. Characters can be on the same
account or on different ones.

The game lets an account in once on each server. While a character's account is in use there, the chain
waits up to 15 minutes and says who has it, then puts that character at its end for one more try. If the
account is still in use then, the character is left out of this chain. Two characters of one account on
two different servers don't wait for each other.

**Start the chain** works in the game selected in the Games list. The bot takes the first character
not done today (the game's day, 00:00 GMT to 00:00 GMT). When another character is in the game, it
logs that one out with the setting menu's Switch account, as a player does, and the chain's
character is logged in by itself, as for a schedule. Then its plan, its day or its gathering runs.

- **A run that ends by itself** (the plan done, the drop time used up, the next level, the daily stop):
  the character is done for today, and the next one comes.
- **Stop**, **Stop every bot**, or `stop` or `quit game` by private message: the whole chain stops.
- `next` by private message: this character is done for today, and the next one comes.
- **A run that fails** (an error, an account the game doesn't have): the character isn't marked, and the
  chain goes on. After two failures it is left out of this chain.
- **A row whose plan was deleted** or isn't there is left out before the chain logs anyone out for
  it. The chain says so, and names the character at the end. Change... repairs the row, and so does
  making the plan again with the same name, even while the chain is going.
- **A game lost** during a run is opened again and the run carried on, unless you turned that off;
  the chain waits for it. Gathering starts again with the Vitality left and the day's gathering so
  far. When the game isn't opened again, the chain opens another one for its next character. The lost
  character gets a new try later and goes on from where it was, so what it bought or sold isn't done
  again. A game you force-close yourself ends the chain.
- **A character done with more than 10 minutes of drop time left** (its plan ended at its own time
  or kill limit) is done again once all the others are, at most twice a day. A character stopped by
  deaths, no potions or broken gear is done for the day.
- **A character stopped with "Stop so I can take over"** (When HP stays low) stays where it is, and
  the chain ends there.
- **A schedule that falls between two characters** waits up to 15 minutes, as it does during a run.
  Stop every bot also drops the schedules that are waiting.

**At the end of the chain**: stay logged in on the last character, or close the game. The setting
**After farming stops automatically** (close the game, shut down) doesn't apply between characters
of a chain. **Let every character run again today** clears the day's marks.

### A lost game, and runs that didn't finish

While a plan or a script runs, Uncle Farmer keeps note of where it is, every 20 seconds: the line it is on, the turn of each loop, how many minutes and kills the current farm has done, the run's own minutes and kills, and the script's `set` values.

**When the game is lost in the middle of a run** (it closed, crashed or froze, or the server logged the character out and logging back in failed), Uncle Farmer closes that game if it is still open, opens a new one, logs in to the same character and carries on where the run was. It says so each time. This happens at most 3 times a day of the game (00:00 GMT to 00:00 GMT) for each character; after that the run ends there. The character's account must be known: log in to it once by hand. To turn this off: **File → Settings → Farming day → When a game is lost during a run**.

When only Uncle Farmer's own link to the game goes silent, because the computer stalled for a moment, it
tries a new link before closing anything. If the game answers with the same character in it, the run goes
on there, and that isn't one of the 3. If the link goes silent again within five minutes, the game counts
as lost. Stop on that game cancels the run while it looks.

When someone logs in to the same account from another PC, the game puts the character out
("Account is logging in elsewhere, you have been replaced offline"). Uncle Farmer says "Hero was
logged in from somewhere else: taking it back", logs it back in inside the same game and carries
on, which puts the other person out. If the character is taken three times in a row without staying
ten minutes, the next tries are five minutes apart. To let someone play the character, pause or stop
its run first: the bot never takes it back then, nor when the account is played on the same server in
another game on the same PC (the run ends there). If the server refuses the account itself (banned, the game too
old, the PC's clock wrong), the run ends and says why, and the game isn't opened again.

When only the connection dropped (your internet for a few minutes), the game isn't closed at once:
Uncle Farmer logs back in inside the same game, again and again. If the server answers but the
login keeps failing for 5 minutes, the game is closed and opened again. Before each try the log says
what the game shows, and after a failed one why it failed. A game that came back by itself while the
run was ending is carried on in, not closed. A run never carries on as another character: if a
different character is logged in, it stops.

**When the server restarts.** The game announces a restart a day or so before, in the notices menu.
The bot reads each new announcement between two fights and says the time ("the server restarts at
06:00 (in 45 min): farming until then"), again 30 and 5 minutes before, and farms until then. In the
last 30 minutes it starts no experience card (the restart wipes its bonus) and doesn't go into an
experience dungeon.

The game also says it in the chat: an announcement an hour before, "The server will be restarted at
6:00 am UTC. Please do not perform important operations before restarting to avoid losing items."
four minutes before, and "The server is about to shut down" seconds before. The bot reads those
lines too (the game's own, never a player's copy), so it knows the time even when it never read the
menu. In the last 5 minutes, and until the server is back, it does as the game asks: no trip to town
to restock, to empty a full bag or to share arnebia in the secret room ("the server restarts at
06:00: no trip to town until it is back"; the farm goes on, and the trip is made after). A job from
the Tools menu, a trigger, a schedule or a script waits where it is, fighting back if attacked, then
goes on ("the server is back: selling shards goes on"). That is every job that moves items or money:
selling, buying, storing, restocking, cleaning the bag, gathering, the daily chores, the crafting
tools, breaking gems, the collection, and the script's buy, sell, withdraw, deposit, market buy and
transfer. Updating shard prices, losing experience, dungeons (they have their own half hour),
bounty hunting, the construction scan and every Check only don't wait. If the restart hasn't come
10 minutes after its time, the job goes on anyway. A job already under way is never cut in half. A
run started just after a restart doesn't wait. A monster written off as taking no damage just
before the server went away (nothing takes damage then) is fought again once it is back.

Once the server is away, announced or not, the bot says so and waits in the same game: a try every
10 seconds for five minutes, every minute up to half an hour, then every five minutes, for six hours
at most and never past the end of the farming day. "the server is back after 12 minutes: going on"
means the run carries on where it was. A server that crashed can leave the character in a world
where nothing works (no hit lands, no NPC answers): when the server has answered nothing for about a
minute and a half (three and a half in a dungeon), the bot logs out with Switch account and waits the
same way. Don't press Log in again and again meanwhile: the game hangs while it looks for the server
and keeps every key for afterwards. The wait isn't counted in the run's results, but a farm's own
time limit goes on. Stop and Pause work as usual.

**When Uncle Farmer itself stopped under a run** (you closed it, an update restarted it, or the computer restarted), the next time it starts it shows the runs that didn't finish. They carry on where they were after 10 seconds; press **Carry on now** to start them at once, or **Don't carry on** (Escape) to forget them. A game is opened and logged in to when the character isn't in one, as a schedule does. While another character of the account is in on that server, the run waits up to 15 minutes. If the account is still in use then, the run keeps its place, and Uncle Farmer offers it again at its next start on the same day of the game.

A run is carried on only the same day of the game, and only with the same plan or script: one you edited since starts from its beginning. Lines such as `stop_when` and `keep_drop` count again on the way, so a time limit still counts the minutes already farmed. A run you stopped with **Stop**, one that finished, or one that ended on an error is never carried on.

A run cut off during its After farming list, or during the `on_stop` block of its script, carries on
with the steps that were left, without farming again. The step or line that was under way starts
again from its beginning. "Back where you started" still means where the run first started. There is
one exception: when a script had ended on a problem and the game then turns out to be frozen, gone
or without a server, the script carries on from where it was, and `on_stop` runs again after it.

Each part of a run that was carried on is saved in the results as its own run; at the end, the results said and written in the log add all the parts up.

A slow game is waited for while it starts (up to 4 minutes) instead of a second one being opened beside it; one that never shows the agent in that time is closed.

### After farming

The same tab says what happens when farming stops by itself: the daily stop, the plan's time, the
drop time used up, a full bag, the last death, broken gear that nothing can repair. Never when you press Stop, never when the bot stops
for you to take over because HP stays low, and never after a run that didn't farm (the Gem Maker,
the Enhancer, Walk to, come, follow). A character chain has its own choice for its end, and an
arnebia transfer doesn't use this one. The choices:

- Do nothing.
- Close the game.
- Shut down the computer. A shutdown waits until every running bot has finished and its game is
  closed, then runs Windows' own forced shutdown (shutdown /s /f /t 60, so no program can hold it
  up) after a warning you can cancel: the bot says it, and a window asks "Cancel the shutdown?"
  (Windows' shutdown /a). It also waits for a chain or a transfer that is between two runs, and for
  a lost game being opened again. Stop, Stop every bot or another choice here cancels a shutdown
  that is still waiting ("Shutdown cancelled.").

## Your character

The bot scans each character by itself (class, skills, keys, potions, fusion beasts, pets).
Character, Settings (Ctrl+P) holds the choices that are yours: how to fight, which potions, which
beast, which pets. Keys and timings are under Advanced.

Advanced, Skills lists every skill the scan found, with its key and what kind of skill it is. For
each one you choose:

- **The bot decides** (the default): the bot picks when to press it.
- **Never**: the bot never presses it, never puts it on an empty key, and never asks you to.
- **Only when HP is low**: kept for bad moments (under the shield and defensive marks on the Low HP
  tab).
- **Whenever it's ready**: pressed in fights as soon as its cooldown allows, before the bot's own
  choice. Use it for a skill the bot leaves alone, such as a stun.

"Skills not in this list" says what happens to a skill you learn or put on a key later. Set it to
Never, and set the skills you want to The bot decides, and the bot uses only the skills you chose.

The other Advanced tabs hold the finer settings: how far to chase monsters on a patrol loop, how far
to keep from bosses, when to rest, when the defensive skills, shields and heal skill come out, the
pet's potions and Rice Rolls, how to travel (walking, cable cars, airships, travel items, VIP), the
danger zones, and the keys for dialogs, discarding and the Action menu.

A few of them matter only when the agent can't do the work itself: "When the agent can't read the
character sheet, open it every (seconds)" and "When the agent can't ask for HP and MP, read MP near
the potion mark every (seconds)", both on the Other tab. "Pause between attack keys when skills
can't be read, or none is ready (seconds)", on the Fighting tab, is used with a working agent too:
it is the wait, at least 0.2 seconds, when no skill is ready. "Try every way out after this many
stuck walks in a row (stop only if none works)", on the same tab, says when the bot stops walking
the same way again and tries a push in each direction, another spot, the map's exit and, if you
allow it (see "Teleport stones and the hearthstone" below), the hearthstone.

The bot reads the keys from the game's own settings each time it scans the character. A key you
change yourself on the Keys tab, and "Attack keys when skills can't be read", are kept until the
game has the same key or you press "Read keys from the game".

The way to anywhere mixes walking with cable cars and airships wherever a ride is shorter: from
Giant Rock City to Tulip City, say, down to its underground and the cable car, then up on foot.
A ride is planned only when it can be taken: transports and airships switched on, and a fare the
character can pay with the arnebia in the bag (rides are free for VIP); otherwise the way is on
foot. The nearest shop or craftsman is judged the same way.

**Bosses.** The bot knows the field bosses by name: Pig-Face Bat King, Man-wolf Caesar, Ice Queen
Los, Cat King Carter, Pharaoh Tar, Elven King Erth, Fire Lord, Whale Monster Bigger, Monkey King,
Barbarian Tyrant, Thunder Lord, Lich King, Meteor Queen Elsa, Dark Priest, Dracula and the rest of
that family, plain and Demonized (data\bosses.json). It never attacks one, nor anything within 40 steps of one, and when a boss
comes within 40 steps it walks to the spot furthest from it, going round it rather than past it, then
farms on. Change the 40, or turn this off, on the Bosses tab. The game files don't say when a boss appears, so it reacts to the
bosses it sees.

Some maps have a zone where their boss may appear. The bot farms it like the rest of the map while no
boss is around. Once it sees a boss it stays out of the zone, until the game says the boss is dead or
it hasn't been seen for 5 minutes on that map. A boss can appear right beside your character there. To
never farm these zones, tick "Always stay away from boss zones" on the Monsters tab of the plan's
farming spot, or write `bosses=avoid` on a script's `farm` line. In dungeons and other special maps the
bot always stays out of them.

Every character has its own settings. A character the bot has never seen gets them from its first
scan.

**Teleport skills.** A Mage's Teleportation (city squares) and an Elf's Elven Teleportation (Soul
Burial Village, mist gods Ruins and the other high-level lands) are used for travel whenever they
make the trip shorter; they cost only mana. The bot walks out of a town's safe zone first (no skill
or attack works inside one), deals with anything attacking it, since a hit breaks the 10-second
channel, gets off its fusion beast, and picks the place from the game's list. A skill on no key is
cast from the combat skills panel of the bag, and is never put on a key for a trip. The places are
learned from the game's menu the first time. A panel that can't be reached, or a skill that opens no
menu, counts as a broken try, and the bot says so. After three broken tries it goes another way.

Where monsters are, a Mage casts Ice Shield and an Elf casts Magic Shield first, since a hit doesn't
break the channel while the shield holds. Magic Shield lasts no longer than the cast, so the end of an
Elf's cast isn't covered. With no shield to cast, the bot doesn't teleport from there: it goes all the
way without the skill, or first to a map without monsters, whichever is shorter. It casts without a
shield only when nothing else gets there.
Advanced, Travel, "Use the class's teleport skill (Mage, Elf)" turns it off.

**Teleport stones and the hearthstone.** Advanced, Travel, "Use teleport stones and the hearthstone
from the bag in routes and when stuck" is unticked until you tick it, and it is the one box that
lets the bot use them on its own. Ticked, routes may use them, and a walk that stays stuck tries the
hearthstone last, never in a town, a dungeon or a wedding hall. Unticked, the bot uses neither,
however stuck the character is: the run ends, and the bot says the hearthstone was not used because
the box is unticked. It then walks to the run's end place if it can, or stays where it is. In a
character chain that character is done for the day and the next one comes. Not tested in the game
yet.

A hearthstone you asked for is another matter and doesn't need that box: the end "home with the
hearthstone", a script's `hearthstone`, `use` and `end_at hearthstone`, "Go to town with the
hearthstone, heal and come back" when HP stays low, a trusted player's `home`, and "To end on a map
without monsters, go home with the hearthstone first". If your hearthstone has another name in the
bag, write it in "Hearthstone item" (Advanced, Other).

**Treasure chests.** Now and then the game announces a treasure chest on a farming map ("There's a
Shining Small Chest in Margit Rainforest..."); the first player to open it gets what's inside,
usually arnebia and shards. When one comes into sight while farming, the bot finishes any fight,
walks to it, selects it, presses Enter and chooses "Open the chest", says so, and the results count
it. It leaves a chest near a boss or more than 80 steps out of its way. Advanced, Fighting, "Open
the chests that turn up while farming" turns it off.

Other players race for a chest, so when it is still there after "Open the chest", the bot chooses
again at once, three times in all. A chest that still won't open is left for 20 seconds, then tried
again for as long as it is there, and the reason is said once. A fight or a boss comes first.

A chest counts only when something came into the bag. When it is gone and nothing came, the bot says
"the chest gave nothing: someone else opened it, or your level is too high for this area": it can't
tell which. If the bag can't be read, a chest gone right after the choice counts as yours.

When the game announces a chest on the map without saying where, the bot looks for it for up to 5
minutes, riding round the farming area. If other players open the chests of that map within two
minutes on average, it stops looking there and says so. "Look for a chest the game announces on the
map", on the same tab, sets the minutes or turns the search off.

**Drop time and the next level.** Character, Settings, Fighting, "Drop time and experience" holds
two reasons to end a run:

- "Stop when the day's drop time runs out" (on by default), with "Drop time to save (minutes)":
  the run ends while that much of the day's public area drop time is still left; 0 uses all of it.
- "Stop before the next level" (off by default), with "Stop when the next level needs less than
  (experience)" (100,000 by default), for a character you keep at its level. The bot reads how
  much experience the next level still needs after every kill; under your number it says so, goes
  somewhere safe and ends the run. It also checks before a run sets out and doesn't start farming
  when the next level is already that close. Inside a dungeon it never leaves (the visit would be
  lost): it says once that the level is close, and it doesn't go into a cave when it already is.

A run that ends this way ended by itself, so the After farming list runs next: put Lose experience
(the XP loser) there to win some experience back. A plan's When to stop page can set either one for
that plan only; in a script, `keep_drop` and `keep_level`.

**XP loser.** Tools, XP loser makes the character die on purpose, so that the next level needs more
experience again. A pass is one run of it: its Start button, a step of a Before or After farming
list, a `lose_xp` line of a script, or a schedule. Its window has three choices:

- "until the next level needs at least this much" is a goal in total: a pass that finds the next
  level already needs that much does nothing.
- "lose this much experience on each pass" loses the amount again every time, so a plan run twice a
  day loses it twice. Carried on after a lost game, it counts what was already lost.
- "as much as is worth it" lets the bot decide. Each death takes the same share of what is left in
  the level, so it stops where one more would take less than 0.05% of the level, at about 97% of it.

The first two keep a number each. "Stop after at most this many deaths" ends the run at that death.
While it runs, the settings it needs for dying aren't saved with your character's.

**Resetting the fighting settings.** Advanced, Fighting, "Reset the fighting settings to their
defaults" puts back what a new character has: the pause between attack keys, the times and casts to
give up a fight, skill pressing, attack range, the chase, "Target keys pick", each skill's use, the
fight readings and the fighting boxes of the character window. Keys, bag, supplies and the rest stay
as they are, the danger zone choices included. A profile keeps the values older versions saved in
it, so this helps when fights have become slow, without deleting the profile. Nothing is kept until
you save.

**Copying settings from another character.** "Copy from another character", at the bottom of the
character window, takes one part of another character's settings: its Before farming or After
farming list, its attack settings and skill use, or its team settings. For the lists, "How, for
lists and supplies" says whether the other character's steps are added (the ones only here stay) or
replace this list. Attack and team settings are always set as the other character's.

The attack settings are the ones "Reset the fighting settings" puts back. Left out are the keys, PK
mode, the fusion beast, the danger zones, walking, and the settings for deaths, low HP, corpses,
bosses, chests, experience cards and the stops (drop time, level, no kills). The team settings leave
out Team Monster Hunting. Each skill's use is copied only between characters of the same class; for
another class the bot asks first and copies the rest. Nothing is kept until you save. Bag lists are
copied from Bag and supplies.

**Exporting and importing a character.** Character, Export character settings writes a character's
choices to a file, and Import character settings reads one after a question. The file can be an
export, a saved profile from the `profiles` folder, or a file with only some of the choices: those
it leaves out go back to their defaults, and the question says so. An import replaces every choice
of the character: fighting, keys, potions, bag, pets, travel, restocking, team, talents, medals,
both farming lists and the Autopilot's choices. It keeps the character's scan, hearthstone place,
gathering places, saved account and the Autopilot's daily schedule. A bot already running keeps the
choices it started with, so stop it and start it again.

Any other file is refused, nothing changes, and the message says what is wrong: `settings.json`, a
plan, an empty file, one that isn't text or valid JSON, or one whose objects and lists are
nested more than 64 levels deep. A file saved with Notepad is read, as UTF-8 or Unicode.

**Demonized elites.** Some maps have demonized elites (demonized Boar, demonized black bear,
demonized Water Elf...), much stronger than the monsters around them. They are fought like any
other monster unless you tick "Leave demonized elites alone" (Advanced, Fighting); then the bot
never picks one, and only fights one that attacks it.

**When HP stays low.** Character settings, Low HP, "When HP stays low" says what to do when HP stays
under the Low HP mark (30%) for a few seconds (3) whatever the potions and heals did: fight on (the
default), stop so you can take over, or, while farming, go to town with the hearthstone, heal to 90%
(three minutes at most), restock and come back. A stop for you to take over is on the spot: no walk
to the end place, no After farming list, and the game and the computer stay on. A hit breaks the
hearthstone's cast; after three tries the bot fights on and doesn't try again for a minute. Without
a hearthstone it says so once and fights on. The third flee within 30 minutes ends the run in town:
the map is too hard for now. Never in a dungeon, on a trip or in town.

**Ride levels.** An airship out of a capital needs a level (26 for Giant Rock City to Sunset City,
up to 86 for Holy Blood City to Dark Night City), and so do the cable cars from Giant Rock City to
Tulip City (45) and to Holy Blood City (60). The bot plans those rides only from that level.

**Bosses that keep coming back.** The patrol keeps clear of bosses seen in the last minute and of
the boss zones in the map data. After three walk-offs from a boss in five minutes, or when there is
nowhere further to go, the bot leaves the map by the nearest door far from it, waits on the other
side (fighting back anything that attacks), and comes back; each time it has to leave again the
wait doubles (1 minute, then 2, 4...). Not tested in the game yet.

**When nothing is killed for a while.** After 10 minutes on the farm without a kill the bot walks to
the part of the farm furthest from where it is; after another 10, again; after 30 minutes it ends
the run the way a used-up drop time does. A farm that fights only some names never stops for this. A
kill, a trip away or a long pause starts the count again, and it never applies in a dungeon. When
every monster left stands in a danger zone the bot keeps out of, it adds "the only monsters left are
in Poison Swamp" (or the other zone's name). Advanced, Fighting, "When nothing is killed for a
while, try elsewhere, then stop" sets the minutes or turns it off.

**The Bosses tab.** Character settings has a Bosses tab (it was a group at the bottom of Advanced,
Fighting). Keeping away: keep away from bosses and the steps to keep (40); leave the map for a while
when a boss keeps coming back (ticked); how many walk-offs within 5 minutes before leaving (3; 0
leaves at once); the first wait (60 seconds) and the longest it doubles up to (300); fight on the
way out and farm the map waited on (ticked); leave demonized elites alone. While it waits away, the
bot farms the other map within 40 steps of where it came in, never in a town, never on a map whose
monsters the data says are much stronger, and never a monster with more HP than half again the most
it fought on the farm. When the game tells the server that the boss died, the bot goes back at once.

While the bot walks off from a boss, some classes use their own skills, if they are on a key and not set
to Never. An Elf casts Magic Shield, and about 20 steps away Invisibility, then does nothing until it
ends. A Priest uses Concentrated Will, and Divine Protection when something holds it in place. A
Sorceress uses Undying Resolve. A Hunter jumps back with Escape. An Assassin uses Shadow Steps, and
Shadow Cloak when the boss strikes. The Mage, the Warrior and the Orc use nothing.

"Keep my distance while fighting a boss", in the "While fighting a boss" group, is unticked. It is for a
character that fights from afar, with the steps to keep beside it (19, from 5 to 30). When a dungeon boss,
or a field boss with "Keep away from bosses" unticked, comes more than 2 steps closer than that, the bot
moves round it to a spot at that distance and shoots on from there. A boss that catches up three times in
a row is fought on the spot for 20 seconds, with the class's shield up. It works while following a player
too, for a healer only as well. Not tested in the game yet.

Telling other players: tick the Team, Gang, International or Global chat to have each boss seen told
there (none ticked to start with), as one English line such as "Death Worm (a boss) on Wolf Prairie
at 105, 100", or your own line, where `%boss%`, `%map%` and `%pos%` are filled in. Each boss is told
once, and one map at most every 10 minutes. A boss that comes back is told again when the game said it
was dead, or after 30 minutes without seeing it.

**Leaving a cable car.** The bot walks to the cabin's door on the side the car is going and steps
out at the game's arrival sound, about 12 seconds after boarding, instead of waiting about 10
seconds more for the game to put it out. An older agent that can't hear sounds tries the door once,
15 seconds after boarding.

The bot knows each field boss's death line from the game's own texts, even when someone else
speaks it (Doctor Meow Meow for Doctor's Super Robot) or the game tells it as a story (Death Worm,
Barbarian Tyrant); the demonized bosses of the Demon World have none. While it waits away from a
boss, a short wait farms within 40 steps of where it came onto the other map; a longer one goes
further, 0.4 steps for each second waited (120 steps for 5 minutes, 480 for 20), keeping clear of
that map's boss and elite zones, and comes back from wherever it is when the boss dies.

### Talents for farming

The **Talents** page of a character's settings lets the bot farm with other talents than the usual ones,
for a character that plays with another talent tree the rest of the time. Nothing changes until you tick
**Change the talents for farming**.

- **Talents to farm with:** the learned talents, from the last scan; "(on now)" marks the ones on. Tick the
  ones to farm with. The gang's talents, such as Brutal, are in the list too: the talent master switches
  them like the others, and they count in the price. One that isn't ticked is switched off.
- **Put the usual talents back when the run ends by itself in a town with a talent master:** and
  tick them in **Usual talents**.
- **Tick the talents that are on now, in both lists** fills both lists from the last scan (press **Scan now**
  on the Overview page first if the talents changed since).

Before a plan or a script that farms sets out (not a run from Tools, such as Dungeons), the bot
reads the talents that are on, which costs nothing. When they aren't the ones ticked, it goes to the
nearest talent master, there and back to the first farming map, even when the run starts on that
map. The talent masters are the city officers, such as Chancellor Bren in Giant rock City or Guard
Captain Suke in Tulip City. There it chooses **Reset Talents**, switches only the talents that
differ, then **submit** and **Confirm**, and checks that the talents are on. It says what the reset
cost.

The game charges 200 arnebia for every talent point the talents put on take, at every reset, even one
that changes nothing. A reset of 183 points costs 36,600 arnebia. So the bot never resets talents that are
already right. Before submitting, it also checks that the character has the talent points and the
arnebia for them, and changes nothing otherwise. A ticked talent the character hasn't learned is left
out. If no talent master can be reached, the run farms with the talents as they are.

When a farming run ends by itself in a town whose talent master is on that map, after the After farming
list, the bot puts the usual talents back. It never makes a trip just for that: a run that ends elsewhere
leaves them, and says so. The next run puts the farming talents on anyway.

### Medals for farming

The **Medals** page works the same way for medals, which cost nothing to change and need no NPC. Nothing
changes until you tick **Change the medals for farming**.

- **Medals to farm with:** every medal of the character, worn or in the bag, from the last scan. The ticked
  ones are worn while farming, and the others come off.
- **Put the usual medals back on when the run ends by itself, wherever it ends:** and tick them in
  **Usual medals**.
- **Tick the medals worn now, in both lists** fills both lists from the last scan.

Before a plan or a script that farms sets out (not a run from Tools), the bot puts on each ticked
medal that isn't worn. A medal of a kind already worn takes that one's place, as the game does by
hand: one Contribution Medal, one star medal, one medal of each other kind. Then it takes off the
worn medals that aren't ticked. Each medal waits about 10 seconds after its own last change, so the
bot changes the others meanwhile. Every change is checked. When a farming run ends by itself, after
the After farming list, the usual medals go back on, wherever the run ended. After you press Stop
they stay as they are.

All Contribution Medals have the same name. Only their bonus tells them apart, so a run reads each one's
bonus once, with the details key, and the lists show it afterwards: "Contribution Medal (plus: When
attacked critical hit resistance increase 3)". This needs the agent that comes with this version: restart
the game once after updating.

## The bag

Character, Bag and supplies (Ctrl+B):

- **Shards:** sort every shard into Throw away, Keep, Store or Sell. A shard you never sorted is
  kept. Throwing away happens right where you farm; storing and selling happen on a bag trip, so for
  those choose "Sell and store by these lists" on the Full bag page. To move a shard, use its list's
  menu (Move to throw away, keep, storehouse or sell), or Alt+Left and Alt+Right. The selection goes
  on to the next shard. To make gems, use Tools, Gem Maker.
- **Other items:** Keep, Store, Sell or Throw away, moved the same way.
- **Supplies:** which potions and food are refilled, and from where. The list offers a row for each
  thing the character uses (its red and blue potions, the pet's potions and food with a pet ticked,
  a toolbox, and any other supply on a hotkey), unticked until you tick them, with amounts that suit
  their cost (refill at / fill up to): your potions 30 / 200, the pet's potions 20 / 100, pet food 3
  / 30, toolboxes 1 / 5, pliers 10 / 50, anything else 5 / 20. An item no shop sells is offered from
  the storehouse only. Sunset City's pharmacist has no Large potions, and the bot doesn't go there
  for them. Each item has one line: adding a name that is already there selects that line and ticks
  it. A line you made or changed is kept, ticked or not.
- **Full bag:** what happens when the bag is full. (Stopping when the day's drop time runs out is in
  Character, Settings, Fighting, with the next level.) Full means full: the bot farms until the load
  reaches its limit (or stops rising just under it while monsters keep dying), unless you set a
  lower mark there, "The bag is full at (% of its load; crafting and gathering outside use it too)".
  The crafting tools and gathering outside a gang's area go by that mark as well. In a gang's area
  only a bag at its whole load counts as full.
- **Equipment picked up while farming:** one box per rarity (Crude, Common, Sophisticated, Perfect,
  Rare, Legendary), none ticked to start with. Pieces of a ticked rarity are thrown away where the
  character stands, every so many minutes (30 to start with, by the clock, trips to town included)
  and when the bag is full. Only pieces picked up during the run are thrown, never one that was in
  the bag before, and the log names each one with its rarity. With "Keep pieces with a bonus" ticked
  (the default) the bot first asks for each piece's details, as the G key does, and keeps one with a
  "plus:" bonus. It asks about at most 30 pieces at a time and throws at most 30; the rest waits for
  the next time. Needs the agent that comes with this version: restart the game once after updating.
- **Copy from another character** (at the bottom of the window) takes another character's
  throw-away, sell, storehouse or keep list (each with what it leaves in the bag), its supplies, or
  its Full bag page. Either add to this character's lists (the items only here stay) or replace them
  (an item only here goes back to the bot's default, but an item you set to Keep here stays on
  Keep). The arnebia reserve is not copied. The window then says what changed, for example
  "Throw-away list: 23 put in, 4 already there". Nothing is kept until you choose Save.

### The arnebia reserve

"Never spend arnebia below", at the bottom of the Supplies page, is the arnebia the bot leaves alone
when it restocks potions. It is the same number the tools use, one for each character, 20,000 unless
you changed it. 0 turns it off. A change counts from the next run. The arnebia transfer has a
reserve of its own. The blacksmith goes by this reserve too (see "Repairs"). Not tested in the game yet.

Potions are bought only with the arnebia above the reserve. If that pays for some of them, the bot
buys that many and says why it bought fewer. If it doesn't pay for even one, it makes no trip and
says so once for each potion in a run: "not restocking Large Red Potion: the arnebia reserve would
be used". There is no smallest purchase, so near the reserve the bot can walk to the shop for a
single potion. When several supplies are short, the ones already at their refill amount are served
first.

If the bag can't be read, the bot doesn't buy potions, says so, and looks again at its next check.
The storehouse costs nothing and isn't held back. The reserve doesn't limit food, toolboxes, pliers,
the hearthstone, talent changes, ride fares or a script's `buy` either.

### Storing items now

Store items now, in the game's menu in the Games list, puts into the storehouse what the bag
manager's Store list says (Character, Bag and supplies; "Move to storehouse" puts an item on it),
keeping the number each rule keeps in the bag, and nothing else: items on no list, or on another
list, stay where they are. It walks to the nearest storehouse, the same way a bag trip does. The log
says what went in, what was only kept, what wasn't in the bag, and what the storehouse didn't take
(when it is full, whatever didn't fit stays in the bag). The list is read when the job runs, so a
change you just made counts.

A full storehouse still takes more of an item it already holds; one it holds none of is turned
away ("item storage is full"). The bot says which items stay in the bag and doesn't take them
back to the storehouse for the rest of the run, unless something is taken out of it.

### Triggers: jobs before and after farming

Character, Settings, **Triggers** has two lists, Before farming and After farming. The jobs:

- **Sell shards** (Sell shards now in the game's menu): the shards on the Sell list, at the nearest Shard Market.
- **Clean the bag** (Clean the bag now in the game's menu): throws away, where the character stands, only what
  is on the throw-away list.
- **Update shard prices** (Update shard prices in the game's menu).
- **Gathering**, as set in Tools, Gathering.
- **Store items** (Store items now in the game's menu): the Store list, as above.
- **Restock supplies** (Restock now in the game's menu): fills every supply switched on in
  Character, Bag and supplies up to its "fill up to" amount, from the storehouse first and then a
  shop, even when it isn't down to its refill point yet.

Each list runs from top to bottom, one step at a time. A step is one of these jobs or a saved
script; select it and use its menu, or the keys under "Editing lists", to switch it off, move it up
or down, or edit it. A step can wait up to an hour after it succeeds before the next one starts
("Delay after success"), and can have Must succeed ticked: if it fails, the rest of the list is
skipped, and in the Before farming list farming doesn't start either. A step that farms (Dungeons,
or a script with a farm or dungeon line) keeps the daily stop. Profiles from before the lists keep
their ticked jobs in their old order.

A Daily chores step set to Must succeed fails only when something went wrong with a chore, after the
other chores are done. A chore with nothing to do doesn't fail it.

A step made by a newer version, for a job this one doesn't have, stays in the list and reads
"Enabled, but this version doesn't have this action". A run says so and goes on, unless Must succeed
is ticked.

A script used as a step can mute sounds with `sound_mute`. The Sound Silencer's saved list is put
back when the step ends, so the next step and the farming that follows hear it, not the step's mute.

Supplies and the bag are still looked after while farming: the bot goes to town by itself when a
supply is down to its minimum or the bag is full. In these lists Update shard prices is skipped
while the prices are less than 8 hours old (on this PC, by any character), and the log says how old
they are.

Above the Before farming list, "Skip this list when the run starts on its first farming map, or next to
it" (on by default) is for stopping and starting again where the character was farming: a run that
starts on the map its plan farms first, or on a farming map one door away from it, leaves the Before
farming list out and farms at once, and the log says so. A run that starts in a town or anywhere else,
or goes into a dungeon first, runs the list as usual. If your plan always starts right next to its farm,
untick the box, or the list never runs.

**Before farming** runs when a plan, or a script that farms, starts - after the character is
scanned and before the day's chores and the first farming line. **After farming** runs when a
farming run finishes by itself: its plan is done, a stop rule ended it (the drop time, a full bag
set to stop, deaths...), or the daily stop came - and before the game is closed or the computer
shut down if you chose that. Neither runs for a Tools job, the walking assistant, come or follow,
and After farming never runs after Stop or Pause.

The two lists are independent: tick a job in both and it runs once before and once after farming;
unticking one leaves the other as it is. Ticked jobs run one after the other in the order above,
each exactly as from the Tools menu, once per stage. A job that can't finish is said aloud and
logged with the reason, and the next job (and farming) still goes on; Stop ends them. Everything is
off until you tick it, and kept per character. The two after-farming boxes that used to be on the
Travel and pets tab are these same settings: what you had ticked there is ticked here. The Tools
menu items still work by hand whatever the boxes say, and running them by hand changes no setting.

## Fighting and staying alive

The bot stands and fights, however many monsters are on it. It never turns its back on a pack
(they follow as fast as it walks and keep hitting). With a pack on it and HP going, it uses the
class's shields and big heals as well as the potions. Damage shields (Formless...) go up on the way
into a fight and on the way out, not only while hitting. A melee character takes a monster with few
others round it before one in the middle of a pack. With nothing on it but HP low, it rests before
the next fight. Only monsters that attack are fought on the way somewhere.

What counts as a monster is the game's own call, the same one its target key makes: townsfolk,
shops, a town's ducks and hens are NPCs, guards and other players' summons are neither, and none of
them is fought. Before every fight the bot checks the target key (V) is on enemies and puts it back
if not; to talk to an NPC it switches to NPCs.

### Rage, marks and combos

A Warrior or Orc, a Hunter and an Assassin press the accumulation-points key (T) every second and a
half in fights. The game answers with rage, marked targets or combos (then fusion power, and the
pet's amiability), so Execute, Whirlwind Slash or Battle Cry are pressed only with the rage they
need, and Marked Shot when two or more targets carry marks (three or more even for a single
target).

On a busy map, a monster another player stands nearer to is often gone before you get there, so
when two monsters are about as far the bot takes the one nobody else is closer to: one another
player is nearer to counts as 15 steps further away.

When an attack is pressed at a monster the game finds too far away, the game answers each refused
press with a short sound. At the first one the bot stops pressing at that monster, leaves it alone
for 3 seconds and goes to the nearest one, and the log says so once for that monster.

A Warrior's Whirlwind Slash, left on The bot decides, is used only on two monsters or more, or in a long
fight.

### Attacking while moving

Tick "Attack while moving" (Character, Settings, Fighting; off by default) and the character keeps
walking while it attacks, when the bot farms or runs a tool. One that fights from afar finishes a monster
on the way to the next; one that fights from close by still stops at each monster. A boss is finished
standing. If the server or the game won't have it, the bot says once that it is off until the next login.
The character may take more hits this way. Restart the game once after updating.

### Potions and deaths

When the last red or blue potion is used, the run stops and ends at its end place (Character,
Settings, Potions), unless a restock rule refills that potion; it warns when 20 are left. When your
arnebia reserve keeps the restock from buying even one, the bot says "red potions can't be refilled:
the arnebia reserve would be used" and then stops. Untick "Stop when the potions run out" there and
it goes on without potions.

With "Before stopping, practise in the secret room" ticked there (off by default), running out of
potions while farming sends the character to practise in the secret room first, where it needs none. The
run ends once the day's practice time is used up or the drop time is down to what you save. When there is
no room, entry or practice time left, it stops as usual and says why. Never in a dungeon or while
following a player.

A potion you chose by name that runs out isn't replaced by another of the same kind. A class that
heals itself (Heal, Healing Wave...) doesn't stop for its red potions while "Heal with the class's
own heal skill" is ticked, as long as it drinks blue potions. With "Use MP potions" unticked, or no blue
potion to drink and no restock rule that can bring some, it stops when the red ones run out and says why.

A time between potions you set yourself is never shorter than the potion's own cooldown: the bot then
waits for the potion, yours and the pet's. While a speed fusion is on, the bot goes by the character's own
maximum HP and MP, so no potion is drunk to fill what the beast adds.

Tick "Stop at a death number I choose" (Character, Settings, Fighting) and set "Stop at death
number" to the death that ends the run. With 3, as it is to start with, the 3rd death ends it,
wherever it is farming. The character respawns in the city first and only then stops, so it is never
left lying dead. Untick the box and the bot never stops for deaths: it respawns and goes back every
time. The number isn't applied while the character follows a player (`follow`), but it is for one
called with `come`.

### Your own skills

The bot reads which skills you put on which keys (both pages, any keys you chose) and what each one
does from the game's own skill texts, then looks after you with them:

- **Heal:** a Sorceress or Priest heals itself with its quick heal (Healing Wave, Heal) below 85%
  HP, in fights and between them; red potions are then only a backup under half HP. A Priest's
  Recover has no cooldown, so it can go at every chance while HP stays under that mark. Advanced,
  Low HP, "Cast Recover (Priest) at most every this many seconds" sets a gap (16, say); 0, the
  default, means no gap. The gap also holds when Recover heals the pet or a teammate. Without the MP
  for the heal skill, the bot doesn't press it and drinks red potions at their usual mark again.
- **Buffs:** long ones (Strong-Arm Aura, Battle Cry, Requiem... lasting a minute or more) are kept
  up all the time, cast again when they run out or when the game says one was taken off you; short
  ones (Bull's Eye, Scorch, Winter Horn...) open hard fights and fights against packs.
- **Debuffs:** the R key's answer says how many debuffs are on you; a class with a dispel (Soul
  Purify, Holy Light, Purification, Dispel Magic) removes them. A debuff the dispel can't remove
  (poison, say) is left alone until something changes.
- **Bad moments** (HP under half, or three or more monsters on you under 75%): first a shield that
  doesn't stop you fighting (Formless, Ignore the Pain, Summon Spirit, Ice Shield...), then a big
  heal cast at once (Sorceress totems, Priest Light of Miracles). Under 30% HP, a shield that stops
  attacks is fine too (Turtle Guardian); one that stops you moving (Ice Barrier, Soul of
  Redemption) only as the last thing under 25%.

These skills are cast standing still, never walking you to a monster. Skill keys and talents are read at
the first fight and again after a pause, so you can change them while the bot is paused.

### Combos

Many talents make one skill set up the next. The bot reads which talents you have ACTIVATED (each
class has two paths that exclude each other; a talent on the other path does nothing) and uses
their combos whenever the skills they name are on your keys. The run's log lists them at the start
("combos: ..."), and Character, Overview shows them after a scan. Some of them:

- **Cleave Combo:** Sweep Attack right after Cleave. **Powerful Leap Attack:** Leap Slash to open,
  then the next skill at once (the global cooldown is halved).
- **Ice Finger:** Aqua Jet, an Ice Arrow into it to condense the target, then Ice Lance (3x damage).
  Without any talent: Ice Lance right after Frost Nova freezes, and Ice Arrow instead of Magic Sphere
  (its Ice Spikes add to Ice Lance). **Freezing Cold:** Ice Storm on its shorter cooldown.
- **Enhanced Explosion:** Corrosion Spell on the target, then Skeleton Explosion, which always crits
  on it. **Divine Whip:** Mind Whip kept on the target, Divine Nova while it is.
- **Steady Hands:** Aimed Shot just before Rapid Arrows or Marked Shot. Ignition once Pyroblast and
  Blazing Storm built all five fire elements. The bot casts Pyroblast and Blazing Storm only with
  Blazing Combo activated.
- **On a critical hit** (Call of the Wilderness, Flame Combo, Crisp Wisdom, Wisdom, Dead Toxin
  Surge, Enrage, Blazing Combo): the skill whose cooldown the crit ended goes next. These need
  agent 28 or newer, the version that tells the bot about critical hits.

Untick "Use the combos of the activated talents" (Character, Settings, Fighting) to fight without
them. The Assassin's order below doesn't depend on that box.

### The Assassin

The Assassin has an order of its own, worked out from its skill and talent texts:

- **Getting there:** the Assassin walks up to the monster itself (with **Attack style** on Automatic): its first hit is then Kidney Strike, not the base attack pressed all the way in. A walk to a monster more than 12 yards off starts with **Shadow Steps** when it is ready. From 8 to 20 yards, **Leap Gouge** teleports it beside the monster - only when nothing is hitting it, since a hit breaks the 2.5-second channel, and only with combos to spend in the window it opens.
- **The critical window:** Kidney Strike and Leap Gouge give 100% critical hit for 10 seconds (they share their cooldown). Relentless Slash gives its 8 combos back on a critical hit and hits 30% harder each time, so the bot presses it again and again through the window. Kidney Strike is used only with at least 8 combos to spend in it, and not on a lone monster about to die (the window is on you, so another monster nearby takes the rest of it).
- **Piercing Shriek** (+50% critical hit for 2 minutes) is kept up: while it is down, the combos are saved for it instead of being spent at 8. A full bar is always spent, and if the bar doesn't reach 20 within 20 seconds the bot spends for 20 seconds before saving again.
- **Then:** Fan of Knives (no combos) on two monsters or more; Relentless Slash while Piercing Shriek is up or its bonus is building, else Rapid Sting; Puncture and Slit Throat on a long fight; Blade Fury Dance (20 combos for one sweep) only on four monsters or more.

Skills set to **whenever ready** still go first, and skills set to **never** are left out. Without the accumulation-points key (T), nothing is saved for Piercing Shriek.

### Empty keys

When a run starts, the skills above and the items the bot uses (the chosen potions, the toolbox,
the hearthstone) that are on no key are put on EMPTY keys: a skill key with nothing on it, a hotkey
1 to = with nothing on it, the game's way (Ctrl+Alt+key in the skills panel, Ctrl+number in the
backpack). A key with anything on it is never changed, not even a hotkey kept for a potion you ran
out of.

The same happens during a run: when the red or blue potions on a hotkey are used up (or the game
puts something else on that key) and the backpack still holds red or blue potions of any size, the
bot says so and puts them on an empty hotkey between fights. With no empty hotkey, items are used
from the backpack between fights. With no empty skill key, the bot can't cast the skill at all (the
game only casts skills from skill keys), so it says which ones it is missing and which of your keys
repeat a skill that is also on another key, for you to decide. Turn it off on the Fighting page.

**Skill page 2.** The bot uses both pages of skill keys. It presses a skill of page 2 without turning the
page, except for a dispel cast on yourself with Shift or to put a skill on a key. If you never use page 2, tick "Use only the
skills of page 1 (never turn to skill page 2)" in Character, Settings, Fighting (off to start with).
The skills on page 2 are then never used, the keys the bot fills are on page 1 only (a heal, shield,
dispel or buff skill only on page 2 goes on a free key of page 1, else the bot says what is
missing), and attack skills are never moved: put the ones you want on page 1. A teleport skill is
never put on a key.

### Repairs

"Repair gear" (Character, Settings, Fighting) has three choices:

- Toolboxes from the bag, else the blacksmith (the default).
- Toolboxes from the bag only.
- No repair. "Stop if broken gear can't be repaired" then does nothing and is greyed.

At the game's first warning that gear is about to break, the bot uses one toolbox, the cheapest in the
bag that covers the damaged pieces, never pliers. A toolbox's limit is the level of the piece, not
yours: Small up to 60, Large up to 80, Alloy any level. The bot asks the game for each damaged piece's
details to know its level, and your screen reader may read them. A toolbox that reaches none of the
pieces isn't used. One that didn't do the job is followed by the next, stronger one. During a fight the
bot waits for its end, 30 seconds at most, for a piece that is only about to break; a broken one is
repaired at once with a toolbox on a hotkey.

A piece that warns again within ten minutes of its repair, three repairs in a row, gets no more
toolboxes. The bot says its name and takes it to the blacksmith, if your choice allows that.

**The blacksmith.** When no toolbox can do it, the bot finishes its fight, goes to the nearest city
blacksmith, and repairs only the pieces that were warned about or broken, at 1,000 arnebia each and never
for diamonds. Then it goes back to what it was doing. It also goes at the end of a run, before the end
place, but not after you press Stop. It never goes below your arnebia reserve: with the reserve at 20,000,
a character with less than 21,000 arnebia isn't repaired there. From a dungeon, a wedding hall, a secret
room or a gang's area it waits until it is out. While following a player it leaves them only for a broken
piece that would otherwise stop the run. A trip that fails is tried again after ten minutes, three times
in all. Not tested in the game yet.

**When nothing can repair it**, with "Stop if broken gear can't be repaired" ticked, the bot goes
somewhere safe and ends the run, also in the middle of a chore, a tool or a trip to town. When it was
farming, the After farming list still runs. Unticked, the bot goes on with broken gear.

Only a warning that comes while the bot is running counts. The game keeps an item's last warning
for as long as it is open, so a warning from an earlier run (already repaired then) is left out:
Tools such as Sell shards, Update shard prices or Clean the bag now no longer spend a toolbox on
gear that is fine. Gear the game shows as broken is still repaired at once, whenever it broke.

### Fusion beasts and your pet in fights

A fusion beast goes on only after 6 seconds without an attack on you or your pet; every hit, or any
fall in your HP, starts the 6 seconds again. Getting off a Swift beast for a fight is never held
back, since its skills are off. When the game doesn't take a beast, the bot carries on and tries it
again later: after 10 seconds, then 20, 40 and so on up to ten minutes while it keeps refusing (the
walking assistant: up to a minute). The log says so once, and again when the beast is finally taken.
The same waits apply when the game refuses the beast at the edge of a danger zone or of Polson
Wetland. When the bot gives up going in there for low HP or fusion power, it waits a minute, then
two, and so on up to ten.

Your pet's HP is watched too. If it falls fast (2% of its HP within 3 seconds) the monsters right
next to it are treated as its attackers and fought first, even when the game didn't report who hit
it. A monster that is attacking you, or one nearly dead, is finished first. It stops once the pet's
HP hasn't fallen for 6 seconds. With the pet out of sight or no HP reading, nothing is assumed.

## Tools

### Keyboard Manager

Right-click a logged-in character and choose **Tools → Keyboard Manager**. Select **Capture current keys** to load the game's two combat skill pages, profession skills, number-row item slots, and quick phrases. Enter a name and choose **Save profile**. Use **New profile** to start with an empty draft, or enter a different name to save a copy.

Use **Edit binding** on each tab to change a slot. **Toggle preparation** on a bound self-buff or shield to cast it on yourself when the profile is applied. A slot marked **Leave unchanged** keeps its current game binding. The **Number keys** tab holds items, fusion beasts and pets, as the game's number keys do.

**Shared with** decides who has the profile: **This character only**, **Every Elf character** (every character of its class; Elf here) or **Every character**. A shared profile shows in the Keyboard Manager of each of those characters, so a new character gets its keys back in one go. When two have the same name, the character's own comes first, then its class's, then everyone's.

Applying puts on what the character has and names the rest at the end: a skill it hasn't learned, an item missing from the bag, a fusion beast or pet it doesn't own, a key the game didn't take. Skills are found by the game's own number (the same for every character of a class, whatever the skill's level), else by name. Fusion beasts and pets are each character's own, so on another character they are found by name; a pet by its exact name, the name you gave it included.

**Delete profile** asks first. When a step of a Before or After farming list, or a script, names the profile and the character has no other of that name, the question lists them and the answer is No unless you choose Yes. The steps are then disabled, not deleted (see "Disabled items"), and a step that would have stopped the run no longer does. Scripts aren't changed: they stop at their `keyboard_profile` line. Saving a profile to another **Shared with** choice does the same for the characters that no longer find it.

Choose **Apply profile** while out of combat and with game menus closed. For automation, add **Apply keyboard profile** under **Character settings → Triggers → Before farming** or **After farming**. The Before farming list can be skipped if you start on the farming map. Use that tab's checkbox to control when it runs. Schedules can run either trigger sequence or a saved script with a `keyboard_profile` command. Place that command at the point where your script needs a different layout.

### Sound Silencer

Tools, Sound Silencer (in the game's menu) mutes game sounds by their number. Type a sound's number
(1 to 99999) and press Add; in the Sounds list, the item's menu (Applications key or Shift+F10) has
Move to Mute List, Move to Sounds List, Rename and Remove. In both lists Enter moves the sound to
the other one (so do Alt+Right from Sounds and Alt+Left from Muted Sounds), F2 renames it, Delete
removes it and Ctrl+N goes to the box for the number. A name is optional. Nothing changes until you
press Save, which stores both lists in settings.json, mutes the Mute List's sounds in the game at
once and closes the window; closing without saving drops the changes. A sound that was already
playing may finish before it goes quiet.

Saved rules are app-wide: they are applied to every game, each time Uncle Farmer starts or a game
connects. A script's `sound_mute` replaces that whole list in its game for as long as that script
runs. However the script ends (finished, Stop, an error, a lost game), the saved rules are put back
and the log says so. In a script used as a step of the Before or After farming list, they are put
back when that step ends, so the farming doesn't get that step's mute. To mute sounds for all of the
farming, put `sound_mute` in the script that farms, before its `farm` line (and after `login`, which
must be the first line), use Run, Autopilot's "One script of the day", or save the sounds in the
Sound Silencer. If you press Save while a script is muting that game, your list is kept, and goes in
when that script ends. Not tested in the game yet.

If a saved list can't be put back on a game, the bot tries again every few seconds and says so if it
keeps failing. Save in the Sound Silencer puts it back at once. When settings.json can't be read,
the window says why, and Add and Save are off, so your list isn't written over. When the game's
sound files can't be read, only Add is off. If the game disconnects while you save, the list is kept
and the window says the muting couldn't be confirmed.

Scripts have two more sound commands: `sound_wait` waits for a sound, and `sound_watch` sets which
sounds the game reports (see the script guide).

### Craftsmen, prices and your reserve

The making tools below can use your own gang's craftsmen, another gang's (type its name), or the
nearest city's; a gang's craftsmen stand in its base's Outer hall. They never spend below your
arnebia reserve, and have a **Check only** button that walks there, reads the real prices and
chances, says what it would do, and spends nothing. After a check the character stays where it
ended, or goes to the nearest map without monsters if it ended among them. The same reserve limits
the potions of a restock, but not talent changes, ride fares or the other supplies (see "The arnebia
reserve").

Each gang sets its prices as a share of a city's: one for its members, one for its allies and one
for everyone else (the gang's manager in the outer hall shows them). Your own gang's are cheaper
than a city's and an ally's nearly as cheap, but another gang's can cost more than a city (170% for
gems in one gang). Another gang is looked for in the Gang Entrance's Allied gangs list first, then
in All gangs. "My own gang's" always means your gang: started in an ally's base, the bot goes to
your own gang's craftsmen. It knows whose base it stands in by the base's name ("Disorder Guild
encampment"). A run started in an ally's or another gang's outer hall comes back to it at its end
by that gang's name (the first time, before the bot knows your own gang, it may go through your
gang's base on the way); one started in your own gang's base, either hall, comes back by your own
way in, since other gangs' inner halls are for their members only.

**Check only** saves nothing: what the window shows is used for that check alone, and the bot ends it with "Check only: nothing was saved or bought." The window shows the same again when you open it, until Uncle Farmer is closed or you press **Cancel**: **Save** or **Start** keeps it. Schedules, triggers and scripts go by what is saved.

### Gem Maker

Tools, Gem Maker (Ctrl+G) has three jobs:

- **Make a gem:** you choose which gem, its level and how many (or as many as it can). It makes them
  from the bag's gems and shards, and fetches more Level 1 shards itself from the storehouse or the
  Shard Broker, a bagful at a time: as many as the bag takes up to your "bag full at" load. The
  Shard Broker sells at most 2000 at a time, so it buys in batches of up to 2000, working out each
  batch again from the bag's room and the spare arnebia; the storehouse hands out a bagful at once.
- **Make the most of my bag:** every shard into gems, then every colour up as far as it goes.
- **Stock shards:** buys Level 1 shards of the chosen gem from the Shard Broker and puts them in the
  storehouse, so a later Make a gem takes them from there instead of shopping. Set "Number of
  shards to stock"; the price limit works as in Make a gem. It buys a bagful at a time (at most
  2000 per purchase), stores it, and repeats. Level 1 shards of that gem already in the bag are
  stored first and count toward the number. It keeps no arnebia back for craftsman fees, since
  nothing is made. It stops at the number, at your arnebia reserve, at a price over your limit,
  when the broker has no more, or when the storehouse is full. Check only reads the price and buys
  nothing.

Make a gem and Make the most of my bag go goes on until it is done or something stands in the way, and says what: the arnebia at
your reserve, no protection rune left, nothing left to make from, no more shards to be had, or the
Gem Craftsman making nothing for three rounds in a row although there is still something to combine
(a round that made nothing because of a slow answer or a menu that didn't open is tried again).

"Make a gem" can make this many more, as many as it can, or until the bag holds this many (the
gems already there count, so starting again after an interruption doesn't make too many). From
level 2 the shards a failed combine leaves are kept for the +20% on the next combines, and become
gems only at the level asked for. Nothing is spent until the craftsman's page names the gem being
made; if the game makes nothing of a batch, the Gem Maker asks for half as many before giving up.

"Put finished gems in the storehouse" (off by default) keeps the bag from filling with finished
gems: gems of the level asked for go to the storehouse just before more shards are fetched and when
the job ends, however it ends. Gems of that level already in the bag go too, and stored gems still
count toward your number. If the storehouse is full they stay in the bag, storing is switched off
for the rest of that job, and the job goes on.

### Gem Breaker

Open **Tools, Gem Breaker** or press **Ctrl+Shift+B**. It uses the Gem Craftsman's **break into shards**. Breaking can't be undone, so nothing is ticked at first, the window shows what would go, and **Start** asks once more.

A gem breaks into 3 gems of the level below, for free, and a Level 1 gem into 3 Level 1 shards. So a Level 2 gem ends up as 9 shards and a Level 3 gem as 27. That is less than it took to make them.

- **Gems to break**: the colours that may be broken.
- **Highest gem level to break**: gems above it are left alone. It starts at 2, so the gems you put in your equipment are safe until you raise it. Gems at or below it are broken all the way down.
- **Break down to**: shards, or gems of a level you choose.
- **Keep at least**: how many gems of each colour and level stay.
- **Enhance Crystals**: Weapon and Equipment crystals have their own boxes, their own highest level and their own number to keep, off at first. They turn straight into shards and cost arnebia, as their page says; the arnebia you keep is never spent.
- **Sell shards by the bag manager's rules**: off at first. Does what **Sell shards now** does: gem and crystal shards marked to sell go to the Shard Market, and what you keep or store stays.

What a break leaves can weigh more than what it took: when the game says "overweight", the Gem Breaker asks for fewer. If not even one fits, it sells when that box is ticked and carries on; otherwise, or when nothing sells, it stops with a message.

### Potion Maker

Open **Tools, Potion Maker** or press **Ctrl+Shift+O**. It uses the Pharmacist in a gang base's outer hall: **Make Medicine** turns Bloods and Pelts into a batch of 50 (or 45) potions for a fee in arnebia (lower in your own gang), and **Fuse Medicine** turns 5 potions of a size into 1 of the next for free (Small to Medium to Large, red and blue, for you and for pets), up to 100 at a time.

- **Potions** and **Pet potions**: how many of each to have in the bag. 0 means it isn't made. The window shows how many you have now.
- **Make them** (Medium and Large potions): from Small ones, fused up, or each from its own recipe. Fusing is usually cheaper: 25 Small Red Potions (one Lesser Blood and half a fee) make 1 Large one.
- **Fuse spare potions up to**: after making, fuse what is over your numbers up to Medium or Large, keeping at least the Small and Medium ones you say.
- **Pharmacist**: your own gang's, or another gang's by its name. Arnebia below your reserve is never spent, and each fee is read on the Pharmacist's page before anything is paid.
- **Take them from**: missing Bloods and Pelts come from only the bag, the town storehouse, the market, or the storehouse and then the market.
- **Most gold coins a piece**: for each material, the most the market may charge. The cheapest lots are always bought first; with 0 any price is fine, still cheapest first. **Most gold coins to spend on materials in one run** caps the whole buy. When a material that has to be bought at the market has no price, the bot names it and asks before it starts.

- **Put the potions made into the town storehouse**: then it works a bagful at a time: it fills the bag with Bloods and Pelts up to its full mark (Character settings, the bag's full mark), makes and fuses, puts the potions in the storehouse and goes again until your numbers are there. Your numbers then count what the storehouse holds too, and the potions you had in the bag before stay in the bag. Making and fusing still work when the bag is over its full mark: only the materials brought in are held to it.

**Check only** walks to the Pharmacist, reads the real fees and says what it would make, fuse and buy, without spending anything.

### Craft equipment

Open **Tools, Craft equipment** or press **Ctrl+Shift+Q**. It crafts a list of equipment pieces at the **Equipment Maker** in a gang base's outer hall (your own gang's, or another gang's by its name) or at the nearest city's blacksmith. Every gang has its own fees, lower than a city's for its members and its allies (another gang's may not be), so the gang is the default; the city is used when the gang's can't be reached.

- **List**: choose the level (30 to 100), the class, the piece and the quality of the recipe, how many (0: as many as there are materials for), and **Add to the list**. The list is crafted from top to bottom; change a line's number, move it up or down, or take it off. The materials one piece needs are shown with what your bag had at the last scan.
- **Quality of the recipe**: a sophisticated, perfect or rare recipe always makes that grade; a normal one makes any grade, crude to legendary, which is how players hunt for a legendary piece.
- **Materials**: take what is missing out of the town storehouse, buy what is still missing at the market (cheapest lots first, never above the most a piece you set for that material, and never above the run's gold limit), or both. When the bag runs out the bot brings another bagful and goes on. When the list is done (not when you stop it), the materials that came into the bag during the run and weren't used go back into the storehouse, if taking them out of it is ticked (if it is full they stay in the bag).
- **Each piece**: throw away the grades you tick as they come; **Keep a piece with a bonus** keeps any piece with a bonus, whatever its grade (a piece whose bonus the game didn't tell is kept too, never thrown blind); put the pieces kept into the town storehouse. **End a line** when one of the grades you tick comes (for a normal recipe), and, if you want, **stop the whole run** when a piece with a bonus comes. Otherwise a piece with a bonus is said and the list goes on (kept when **Keep a piece with a bonus** is ticked); the summary at the end names each one.
- Arnebia below your reserve is never spent. Each fee is read on the artisan's own page before anything is spent, the materials are checked in the bag before confirming, and only pieces crafted in this run are ever thrown away or stored.

The bot walks the artisan's menus by their commands, not by their words. Recipes it hasn't read in the game yet come from a player's notes; at the artisan it finds them by their materials and remembers the game's own (in `profiles\_learned_craft_recipes.json`).

A price you typed counts when you start, save or choose another material, without pressing **Set that price** (to take a price off, type 0 and press it). When **Buy what is still missing at the market** is ticked and a material that has to be bought has no price, the bot names it and asks first, because it would be bought at any price.

**Check only** walks to the artisan, reads each line's fee and says how many pieces the bag makes, without crafting or buying anything.

### Equipment Enhancer

Tools, Equipment Enhancer (Ctrl+Shift+E) enhances your equipment up to the level you choose (+12 at
most), with protection runes. It makes its Enhance Crystals from crystal shards out of the
storehouse or bought at the Shard Broker: a stock of crystals before it starts, and a set number
more when they run out.

The Forger enhances only what is in the bag, never what you wear, so take a worn piece off and scan
the character first. "Equipment to enhance" lists the gear that was in the bag at the last scan; a
note above it says when there is no scan or nothing to enhance. A piece you chose earlier that the
scan no longer has stays in the list as "chosen before" until you untick it.

When the bag holds several pieces of the ticked name, alike in quality and level, all of them are
enhanced, one after the other, and the bot says when it starts the next. A spare copy in the bag is
enhanced too, with the crystals, arnebia and runes that costs, so put it in the storehouse if you want to
keep it as it is. Pieces that differ only in their gems count as alike.

If they differ, those already at your goal are set aside, and if one kind is left, it is enhanced (of a
+12 and a +3 with +12 as the goal, the +3). If several different ones are left, the bot touches none and
says so. The same goes when the only piece of that name is worn or broken.

When a run stops before your goal, the bot remembers the pieces it had taken up, and the next run goes on
with exactly those, the most advanced first. Another piece of that name is left alone until they have all
reached the goal, or until you change the goal or untick the name.

### Hunting bounties

Open **Tools, Hunting bounties** after your character has landed the killing blow on a boss. Each officer pays for bosses of his own, so tick the officers you want: Guard Captain Suke, Chancellor Bren, General Paul, or Colonel Demar. The bot visits them from nearest to farthest and tells you what each one answered. **Check only** walks there and reads the menus without collecting.

This is not a daily chore, so you can run it whenever you have something to collect. In a script, use `bounties` or `bounties check`.

### Construction scanner

**Tools, Construction scanner** shows how far your gang's constructions are: the Magic Cannon and Supply Camp being built, and the Crystal Turret and Wall barricade of each of your gang's own highlands. **Scan the constructions** visits each one without repairing or building anything. Open the window again afterwards to read the result, the least complete first. The window shows everything. What you publish shows only what is under 100%.

**Include highlands taken from other gangs**: tick this to also scan the highlands your gang took from other gangs. It is off by default. Daily chores repair only your gang's own highlands unless you tick **Also repair highlands taken from other gangs** there.

**Publish when the scan finishes, without asking**: tick this to publish the report as soon as the scan is done, in every way ticked under **Publish as**. It sends nothing if everything is at 100%, and leaves out a way whose report hasn't changed since you last sent it that way.

**Publish as** has three check boxes: **Gang announcement** (ticked to start with), **Broadcast (with a sound)** and **System message**. Tick one or more; they are sent one after the other, and the log says which went out, which the game didn't confirm and which weren't sent. With none ticked, Publish asks you to tick one.

**Highlands first**: tick this to list the highlands before the Magic Cannon and Supply Camp, each group the least complete first. It changes the report in the window, Copy, what is published and schedules, not the order the bot walks in. It is off by default. When it changes the order, the published report starts with "Gang constructions, highlands first".

**Copy** puts the report on the clipboard. A gang elder can also **Publish** it. The bot always asks first, and shows the text for each way. The report is kept once for the whole PC, and your characters may be in different gangs, so a character publishes only a report it read itself. The window says who read the last one. A new announcement replaces only the older reports published by the same character, never another elder's.

Tick **Put each highland on its own line** to publish a gang announcement as a list: the title first, then a line for each camp and each highland, with a highland's turret and wall together ("highland 80: turret 95.0%, wall 98.0%"). The setting is kept for all your characters and also applies to a scheduled announcement. A script can choose for one line with `lines=yes` or `lines=no` after `publish=announcement` or `auto=announcement`. A broadcast and a system message turn a line break into a space, so they are always one line. The game's agent must be up to date; if it is too old, the announcement goes out as one line and the log says so.

A report is sent whole, up to the game's own limit of 1000 characters, which fits every camp and highland a gang can have. A place the bot couldn't read isn't counted as finished: the report says how many there were, and when everything it did read is at 100%, nothing is published.

To do this automatically, open **Run, Schedules**, go to the **Tools** tab and add one of the three "scanning the constructions" tasks for your elder. At the set time the bot scans and publishes without asking. It publishes nothing when everything is at 100%, or when the report is the same as the last one this character sent that way.

In a script, use `construction_scan`, `construction_scan publish=broadcast` to send the last report, or `construction_scan auto=broadcast` to scan and send it if there is something new. The kinds are `announcement`, `broadcast` and `system`; give several with commas and no space, such as `publish=announcement,system`. Add `taken=yes` to also scan highlands taken from other gangs, or `taken=no` to skip them, and `highlands_first=yes` or `highlands_first=no` for the order. Without them, the check boxes in the window decide. Schedules follow those boxes too, but each scheduled task keeps its own way of publishing.

### Daily chores

Tools, Daily chores (Ctrl+Shift+D) does what a character can do once a game day (the game's day
starts at 00:00 GMT). Each chore is done once a day: the bot writes down what it did, so starting
it again doesn't donate twice. It writes a chore down only once the game has answered. A menu that
doesn't come is asked for 3 times in all, and if nothing comes the chore stays due. The order is bank,
pet rebirth, Contribution Chests, construction, turret firing, Animal Shed, donation, secret room. Most
of this is not tested in the game yet.

Pet rebirths, Contribution Chests and construction builds each have a list: None, 1 a day or 2 a day.

- **Bank:** the deposit income and every Value Product card's daily income. The bot says what reached
  the bag. If nothing arrives and the game says nothing, the bank stays due.
- **Pet rebirth:** the day's free rebirths of the pet you choose (the name from the character
  scan works, though the Pet Trainer may call the kind a little differently: "Eagle" there is
  "Wild Eagle"). Rebirths that cost diamonds are never used. A rebirth re-rolls the pet's assets and
  can lower them: with a number in "Stop when the pet's assets reach" (empty to start with), the bot
  makes none once the pet has that many, or when they can't be read. When more than one of your pets
  answers what you typed, none is rebirthed: type its full name.
- **Gang:** the once-a-day donation you choose (10,000 or 20,000 arnebia, or 20 diamonds, never
  below your arnebia reserve) and the day's construction: the game allows two builds a day,
  builds and repairs together ("you've already built twice today"). Building costs nothing: each
  one pays gang contribution, gang points and, from a colonel's rank up, arnebia (3,000/3,000/6,000
  for a general). Tick the places it may use; it goes through them in this order and stops
  once the day's builds are made: your gang's highlands under 100% (every one listed under Occupied
  Highlands: a damaged Crystal Turret or Wall barricade is repaired, back by the Teleportation
  circle), the Magic Cannon or Supply Camp being built, the East and West posts that are open, then
  highlands at 100% (the game rewards those repairs too). "Build first" can put the posts and camps
  before the damaged highlands. A build counts only when its arnebia arrives or the game says you built
  there today. On the day a character joins a gang the
  game allows neither donating nor building.
- **Animal Shed:** feeds the gang's breed beast once a day (500 gang contribution, 500 gang
  points and 2,000 arnebia), apart from the two builds.
- **Secret room:** the list at the top of its page says what the room is for: don't use it, share
  arnebia only, practise only, or practise and share. Sharing works once in each half hour of the clock (from :00
  and from :30), 5 times a day, and both players get arnebia. So the bot doesn't stay: it goes in
  a little before the half hour (10:28, say), shares, shares again once 10:30 comes, and leaves.
  While farming it does that by itself: it leaves the farm a few minutes before a half hour whose
  share isn't made yet (10 minutes by default, the walk there included) and comes back, about once
  an hour, until the 5 are made. It shares with the players you name first, or anyone in the room. A
  share counts only when the game confirms it. After two trips in a row that shared nothing, it makes
  no trip for two hours. Practising (an assistant kills for you) lasts the minutes you set, once a day:
  time inside comes out of the day's public-area drop time.
- **Contribution Chests:** at Guard Captain Suke on Tuneful Wetland, top-level contribution (not
  gang contribution) for Contribution Chests, 5,000 each, two a day at most. None until you choose a
  number on the City tab. An exchange that brought no chest and spent nothing isn't counted.

**While the bot is in the secret room** it looks after the character. A full bag is thrown away and
stored at the room's own storehouse by the lists of Bag and supplies; nothing is sold there. If it is
still full while practising, "When the bag is full" decides. With harvesting ticked, fresh corpses are
harvested. The character can't attack there, so nothing is fought. Trusted players' commands are obeyed
within seconds. Practising ends at the drop time you save and before the next level, if you asked for
those. Stop leaves the character in the room, and the bot says so. As the visit ends it says how many
monsters the assistant killed.

"Also repair highlands taken from other gangs" (off by default, with the highlands ticked too)
repairs the highlands your gang occupies from other gangs as well.

**Turret firing.** A character can be the keeper (administrator) of a highland's Crystal Turret,
which can fire once a game day. On the Turret firing tab, tick "Fire each turret once a game day",
list the highlands where this character keeps the turret (80 for highland 80), and choose what to
aim at:

- **Our gang's area** (the main mansion, the mining area, the lake or the herbal garden; choose one
  your gang has): the shot kills the first player the game marks as a foreign player who can be
  bombarded. Never a player of your gang, one the game protects, one on "Players never to shoot", or
  one "Who to spare" covers: everyone close to you (your other characters, your team, your trusted
  players and your friends in the game; the choice unless you change it), trusted players and your
  characters, friends and your characters, or only the names you typed. When a list that choice needs
  can't be read, it doesn't fire and says why. With nobody to shoot it doesn't fire either.
- **Other gangs' highlands**: entries such as "Northwind, highland 7", with the gang's name exactly
  as the turret's list shows it. A shot takes 5% off the part it hits: the turret, the wall, or the
  higher of the two (the wall when they are equal). A target can be paired with one of your turrets;
  each turret fires at its paired targets first, then the unpaired ones, then the fallback highlands, in
  list order, and never at a target paired with another turret. "Don't fire at a highland at or
  below this percent" leaves a target alone (not the fallback highlands). A highland no longer under the
  gang named, or occupied by another gang, is skipped and the log says so, unless it was added with
  "Fire at it even when another gang occupies it".

The lists' menus (Applications key or Shift+F10) have Add, Move up, Move down and Remove, and the
keys under "Editing lists" work in them. Ctrl+Space on a target or a fallback highland turns "fires even
if occupied" on or off. A turret visited for a repair fires during that visit; after construction,
the bot goes to each turret that hasn't fired yet that day. A turret is marked done when the shot is
made, or when the game says it already fired today or that this character isn't its keeper. One that
didn't fire is tried on 3 chores runs a game day, and the result says what happened to each. Saving a
change to the firing settings makes those due again. Check only opens each turret's Fire menu and says
what it would hit, without firing.

Check only walks to each NPC and reads the menus without collecting, spending or entering. Tick "At the
start of every plan or script run, first do the day's chores not done yet" (the When page) and each
run does them first, even a script that has no `farm` line. A run started from a Tools window
doesn't. In a script: `chores`, `chores check`, or `chores only=bank,donation`.

At the start of plans and scripts, a chore that can't finish is tried 3 times a game day at most, then
left until the next day. Tools, Daily chores always tries it. A daily stop time that comes during the
chores lets them finish, 30 minutes at most, and the run then ends without farming; practising in the
secret room ends at the stop time itself. A run refused at its start (past the stop time, no drop time
left, the next level too close) still does the day's chores, without practising.

### Gathering

Tools, Gathering (Ctrl+Shift+F) fishes, mines or collects herbs: whichever of the three the
character has learned (a character learns one, at the gang's Guru Elder or Master Pepper). The
window says which skill the last scan found and its rank, from Newbie to Grand Master.

- **Gangs' areas first:** a gang's Lake, Mining Area or Herbal Garden gives more than the open
  world, the higher its level and saturation. On the Gangs tab, list the gangs to gather in, in
  order: your own gang ("Add our own gang") and any other gang by its name ("Add a gang by name", as
  the Gang Entrance's list shows it), for players who gather in a friend's or an allied gang. The
  bot goes to each in turn: into the gang's base (another gang is found through the Gang Entrance's
  "Allied gangs" list, then "All gangs", which takes it straight into that gang's outer hall), talks
  to the entrance for your skill, reads its level, saturation and fee, and goes in, for a fee up to
  the limit you set and never below your arnebia reserve. An area dearer than your limit is left for
  the rest of the day; raising the limit lifts that. An area under the lowest saturation you set on
  that tab is skipped, and looked at again on a later run. Each gang's area once a game day. After
  half an hour the game puts you back outside and the bot goes on to the next gang. It sells what
  you carry before each one, since that half hour can't be left and taken up again.
- **Then outside:** at one of your own places, or one where the game has been seen letting players
  gather. To add a place, stand where you fish, mine or collect herbs by hand and press "Add where I
  stand": the bot stands on that very spot. In "Your places", Enter or F2 renames a place, Delete
  removes it and Ctrl+N adds the one where you stand. With "The best for this character" it takes
  the highest-level area whose monsters are at most a few levels above you (5 by default). When your
  level can't be read from the character sheet, it says so and goes nowhere: try again.
- **A place that doesn't work:** a place where the game never starts gathering is remembered and
  left alone until the skill's rank rises. One you chose or added yourself is tried once more at the
  start of each run; if the game still refuses, the bot goes on to another place. If the way to the
  place you chose can't be walked, it says so and gathers nowhere else.
- **Starting and while gathering:** the bot does what you do: Right Ctrl on the skill in the bag's
  Profession skills panel, "Start", then "Confirm". From then on the game gathers by itself every
  two seconds until it is stopped or another skill or item is used. In a gang's area the bot
  leaves it to the game for the half hour. Outside, monsters come, so it looks after you the whole
  time: potions and heals as in any fight, fighting whatever attacks you, then back onto the spot
  and starting again.
- **The bag's load first:** before it sets out to a gang's area or a place, the bot looks at the
  bag's load. With less than 1,000 left (900 to 1,000 is safe; Selling tab) it says the bag is
  full, sells first if you let it, and only goes when there is room. No gang's area is entered
  without that room, since its half hour can't be left to sell.
- **Selling:** when the bag is full outside it walks to the nearest Aquaculture, Ore or Herb Buyer,
  sells, and comes back (or stops, if you choose). Everything the buyer lists is sold, except what
  you keep in Bag and supplies (an item set to Keep, or the number you keep of it). It sells once
  more at the end.
- **Selling before going out:** with "Always sell the gathering before going outside" ticked
  (Selling tab), the bot sells the gang collection and checks the bag before it travels to an
  outside spot, even with ordinary selling off. If a sale leaves items behind it tries again while
  it can sell more; if the sale can't be finished, outside gathering stops. With "Put it in the
  Storehouse instead of selling it" ticked, it stores the gathering there instead.
- **When it stops:** when Vitality runs out for the day (more costs diamonds, which the bot never
  spends), or after the minutes you set. Outside you can also keep some Vitality for later: "stop
  when Vitality is down to" (When to stop tab) reads the Vitality on the character sheet while it
  gathers, and doesn't set out at all when it is already that low.

The report at the end says "gathered at ..." for each place where the skill was cast, however the
run ended.

**Items with no rule.** An item you never sorted is shown under Keep in Bag and supplies, but that
isn't a Keep you chose: Gathering sells it like the rest, what was in the bag before the run
included. To protect one, move it out of Keep and back, or add it by name with "Add an item". Or
tick "Items with no rule: touch only what this run picked up" (Advanced, Other; off until you tick
it). Then the bot sells and stores only what the run itself gathered of those items. What was in the
bag at the start stays, and so does what the run bought or took from the storehouse. It says once
what stays and why. An item you gave a Sell or Store rule is never limited by this. Not tested in
the game yet.

A run that is carried on after a lost game keeps its own start of the bag. A run you stop and start
again begins from the bag as it is then, so what the first run gathered and didn't sell counts as
yours from before: give those items a Sell rule. If too many of them fill the bag, the run ends
because the bag is full. When the game doesn't send the bag, the bot can't tell what is new, says
so, and touches only the items that have a rule.

Check only reads the gang area's entrance and says where it would gather. Sell the collection now,
in the game's menu in the Games list, sells the fish, ore and herbs in the bag from wherever you
are: the buyer for your gathering skill first, then the buyers for the other goods it recognises,
however you got them (gathered, bought at the market or otherwise). What Bag and supplies says to
keep is never sold, nor the number you keep of an item. Gathering itself still sells only what it
gathers. In a script: `gather`, `gather check`, `sell_collection`, `sell_collection fish` or
`sell_collection all`.

### Shard prices

Shard Market prices change. Update shard prices, in the game's menu in the Games list, walks to the
nearest Shard Broker, reads its list and keeps the prices in `data\shards.json`, the price list the
bag manager and the results use. A price is kept only when the price the list shows and the price
its row sends to the game are the same, sane number; any other row, and any shard the list doesn't
show, keeps its old price, and the log says which. Nothing else in the file changes. In a script:
`update_shard_prices`. An update of Uncle Farmer doesn't replace the prices you read. When a new
version comes with a different price list, they only count as not read yet, so a Before or After
farming list that updates the prices reads them again.

### Shops and the Shard Market by index

With agent 53, the Shard Broker's list, its buy and sell menu, and a potion seller's list are
chosen in by their rows instead of walking down the list a key at a time. The agent knows these
menus as the game showed them in every city they were seen in. It first checks that the whole menu
is that one, that the row holds the item's own number in the game, and that buy is buy and sell is
sell; if anything differs it chooses nothing and says why. The bot then goes by the menu's text as
before, except in a buy or sell menu that came up for the wrong shard: there it chooses nothing at
all. Other shops (the grocer's) are always chosen in by text.

Once the bot has found an item there, it picks that item by its number after that, without reading
the list again; the agent still checks the whole menu first.

### Every other menu

With agent 55, an NPC's menu entry is chosen where it is, in one step: the bot finds the entry by
its text in one reading of the menu, and the agent chooses it as Enter would, once it has checked
the menu is still the one read. There is no walk down the list, and the game doesn't speak each
entry on the way. When that can't be done (an older agent, or the menu changed), the bot walks to
the entry with the keys the shorter way round: the game's menus wrap, so an entry near the bottom is
reached by going up past the top.

### Dungeons

**Gathering notes.** A run started inside a gang's gathering area gathers there until the session
ends, then goes on. "Put it in the Storehouse instead of selling it" (Selling tab) takes what is
gathered to the nearest storehouse wherever the bot would sell it; what doesn't fit stays in the
bag. Any action key stops gathering, so the bot never presses anything on a skill that is still
gathering, and starts gathering again right after a potion, a pet command or a fight of its own.

Tools, Dungeons (Ctrl+Shift+G) runs the experience cave a character can enter once a game day:
Spider cave (level 40, entered at water curtained cave), Scorpion Cave (level 60, thousand miles of
rivers), the Bottomless pit (level 80, Valley of Luxuriant forests; not tested yet) or the White
Bone Cave (level 90, ancient Sealed Land, reached by cable car). The game lets each character into
one of them a day, not one of each. The visit gives 15 minutes inside; the aim is as many kills as
those minutes give. A dungeon run started while the character is already inside one of the caves
hunts on until the game moves it out. When the day's visit is already used, the bot says so.

**Never out of a dungeon by the bot's own doing.** Leaving a dungeon yourself loses the day's visit,
so when the bot finds the character in one with somewhere else to go (a run started inside, a tool,
the Before or After farming list, the end of a run), it farms the dungeon until the game moves the
character out, then goes on. When your own treasure chest is there at the end, it opens it to go
out. After 2 hours still inside, the run stops there. A wedding hall is never left either: its NPC's
gift would be lost. Walk to, following a team leader and coming to a player who called are not
affected.

- **Caves tab:** choose the cave, or "The highest cave my level lets in" (the default). Below it
  the window says whether this character has had its cave today. A cave above your level isn't
  tried; the bot says so.
- **Supplies tab:** what to have before setting out: the pet's blue potions (25 by default), Pet
  Rice Rolls (3), your own blue potions (50) and red potions (30). Each row uses the potion on your
  hotkey (else the strongest in the bag) unless you choose one; 0 means don't look. The food row's
  "The character's usual pet food" is the one in Character, Settings, or Pet Rice Roll. What is
  short is taken from the storehouse, then bought, before the bot sets out. Potions are bought only
  with the arnebia above your reserve. If something is still short it doesn't go (or goes anyway, if
  you choose). The pet's rows count only with a pet ticked in Character, Settings.
- **Inside:** the bot rides to the entrance, chooses "Enter the dungeon", and from the cave's safe
  landing it never stops: it takes the nearest monster it can walk to within 90 steps, and only
  walks its loop round the cave when there is none. A character that fights from afar shoots
  whatever comes into reach on the way, without stopping, and walks on to the next one the moment
  the game reports a kill. It weighs each skill by the damage it would do, an area skill once for
  each monster it would hit, so an area skill goes as soon as that beats the best single hit. Only
  the Mage's Blizzard and Icicle, whose texts give no damage, wait for a number of monsters, and you
  can set it. For every class the bot counts what each area skill would really hit, by the skill's
  own shape: an arc in front (Multi Shot, Ice Storm, Fire Surge, Holy Light Wave...), straight ahead
  (Sweep Attack, Flesh Cleave), a ring round you (Whirlwind Slash, Frost Nova, Divine Nova) or an
  area where it lands (Blizzard, Skeleton Explosion). Shots on the way use instant skills only,
  since walking on breaks a channel. Monsters come back about 30 seconds after they die, at random
  anywhere in the cave. In simulated visits on the caves' real walls, which loop it walks hardly
  mattered, but chasing 90 steps instead of farming's 40 gave a caster 5 to 13% more kills. It
  drinks instead of resting, keeps the pet out, its HP and MP up, and its amiability up with Rice
  Rolls. With no pet ticked in Character, Settings, it looks after the pet that is out for the
  visit. Nothing sends it out early: no restocking trip, no full-bag trip, no secret room visit,
  since a visit can't be taken up again.
- **Kills:** the bot counts your pet's kills as yours, as the game does in the report it shows
  when you come out ("Monsters Killed").
- **The end:** after 15 minutes the game moves you out by itself (if it ever doesn't, the bot
  leaves through the Action menu). Then it goes to the place on the Where to end tab: back where you started it (the default), a place you choose, home with the hearthstone,
  or where it is.

Check only says what is short and which cave it would go to. In a script: `dungeon` or
`dungeon check` (put `end_at` first to choose where it ends).

### Market searcher and buyer

Tools, Market searcher and buyer (Ctrl+Shift+K) is a window for the player market, the Ansible
Space-time Marketplace, with two tabs (Ctrl+Tab): Search and Results. After a search the character
stays at the marketplace, so the next one starts at once.

The Search tab lists what is for sale by category (My list, All items, or one of the game's 14):
how many lots, how many in all, the cheapest and the usual price, and how many sellers. "Refresh
the market list" walks to the nearest marketplace and reads every category (a minute or two);
"Also count sellers" looks at every lot's details too (about ten minutes the first time, then only
new lots). Each server has its own list.

Enter on an item finds all its lots. "Search for" can also be cheapest first (with "Most a unit", it
stops at the first page that costs more), by seller ID (it stops once all 10 lots a seller can have
are found), or a whole category; "Pages at most" limits how far it reads. The category chosen at the
top limits the search too, except in My list, and the status says which one was searched: choose All
items to look everywhere. Lots appear in Results while the bot reads, each in its place by price.
Stop in this window ends only the market job and keeps what was found.

An item you search for goes into My list. "Delete from my list" (or Delete) takes it off, after a
question. My list and the seller IDs are the same in every market window.

To buy, tick lots in Results with Space, set how many of each, and press "Buy the ticked lots": one
question names the lots and the gold coins in all, and nothing is bought before you say Yes. Lots in
their first hour on display are never bought, "Spending limit" stops the buying before more would be
spent, and "Check only" says what it would buy within that same limit. "Detail of the last buy or
check" says what became of each lot. "Save as CSV" writes the results to a file.

In a script: `market` (see the script guide). `market buy item="Lesser Blood" count=20 max=10` needs
`max=`, the most gold coins a unit, even with `check`; without it the script is refused. `max=0`
means any price. The name is a whole name unless you add `partial`, and `cap=` limits the whole buy.

"Search my whole list" looks for every item of My list in one go, each with its own "Most a unit",
reading each category once, cheapest first. A purchase the bot can't be sure went through stops the
buying, and a lot the game refused with "you act too fast" is tried again.

### Buying collection items

**Tools, Buy collection items** (Ctrl+Shift+L) buys collection items at the player market by itself: the fish, ore and herbs gathering brings, which the town's fish, ore and herb buyers take for arnebia.

Choose:

- **Items to buy**: tick them in the list (what the buyers take), or type other names, separated by commas, as the game writes them. A name is a whole name: "Milkfish" never buys a "Flying Fish".
- **Most gold coins a unit**: a lot that costs more is never bought.
- **Items a day, at most**: the game allows 500 a day. The count starts again with the game's day, at 00:00 GMT, and is kept for each character. **Bought today** shows it, and you can correct it (after buying by hand, for instance).
- **Sell all the bag's collection of the kinds bought to the town's buyers when done (except what you keep)**: only when something was bought. It sells everything of those kinds in the bag, what was there before included, but nothing you set to Keep, nor the number you keep of an item.
- **When the bag is too heavy**: stop buying, or sell the bag's collection of the kinds bought in
  the same way and buy on (five times at most).

The bot walks to the nearest marketplace and reads the collections in price order, cheapest first. It buys every lot of your items, all of it or what is left of the day's count, until a lot of your items costs more than your most a unit (every later lot costs as much or more), the day's count is reached, or the list ends. It reads at most 30 pages in one run, and says so when there were more. Lots in their first hour on display can't be bought yet, and are passed over. What arrives is counted from the bag.

It stops at once when the game says the day's collection items are all bought, or that there aren't enough gold coins; a lot that can't be had (gone, or new on display) is passed over, and ten in a row end the run. **Check only** buys nothing and says what it would buy.

It is also in the Before and After farming lists, and a script runs it with `buy_collection` (`buy_collection check` to only look).

### Arnebia transfer

**Tools, Arnebia transfer** (Ctrl+Shift+T) moves arnebia from a character made for paying (the
**payer**) to your **main character** of the same account. The game has no way to give arnebia from
one character to another, so it goes through equipment, at a loss you accept:

1. The payer buys a piece of equipment from the Weapon Merchant (or the Armor Merchant), enhances
   it at the Forger with Enhance Crystals it makes from shards (bought at the Shard Broker when the
   bag has none), and puts it in the **Soul Storehouse** of Giant Rock City. Enhancing binds a piece
   to the soul, and the Soul Storehouse is the one place an account's characters share such pieces.
2. The main character takes those pieces out, breaks them down at the Blacksmith (one crystal for
   each enhancement level), breaks the crystals into shards at the Gem Craftsman and sells the
   shards at the Shard Broker.

That is one lap; the bot does lap after lap, one character after the other in the game selected
when it starts (Switch account between them, each logged in with its saved account), until the
payer can't pay for another piece. Then it says what the payer spent, what the main character
received and how much was lost on the way.

In the window:

- **The payer** and **the main character**: two characters of the same account whose account the
  bot knows (log in to each one once by hand). Both must be on the same server: the Soul Storehouse
  is not shared between the two servers, so the transfer doesn't start between an S1 and an S2
  character, and says why.
- **The piece to enhance**: the best weapon for the payer by default, the one of the highest level
  its class can use (from its last scan: Character, Scan now). A level 30 piece takes Level 2
  crystals: it moves about three times more a lap than a level 15 one, and loses a little less.
- **Enhance each piece to**: +1 to +5, +5 by default. Each level gives one crystal back; from +3 a
  failed try takes a level away (and says nothing), so the bot reads the piece's level after each
  try. No rune is ever used: a rune the Forger's page shows ticked is taken off first.
- **Pieces bought in a lap, at most**, and **Arnebia the payer always keeps**. A piece is bought only
  when the arnebia also pays for enhancing it (and the ones already bought), on average.
- **Where the payer's Forger and Gem Craftsman are**, and **the main character's Gem Craftsman**:
  the nearest city's, the character's own gang's (cheaper), or another gang's by name.
- **Each piece, on average** says what one piece costs the payer and what reaches the main character.
- **Where the transfer is** shows what is in hand and the totals so far. **Start the totals again**
  sets the totals back to zero (what is in hand stays and is handed over).

Nothing of the main character's is touched: only the pieces the transfer bought (by their own number
in the bag), the storage numbers that appeared after its own deposits (the Soul Storehouse also lists
every piece your account keeps there; when two new ones of that name appear at once, none is taken for
the transfer's and the bot says so), and the crystals and shards those pieces gave (by count). On the
payer's side, the crystals and shards already in its bag are used first, before any are bought; the
totals count arnebia only.

Until the Forger has taken a piece from the payer once, only one is bought: a piece it refuses (the
class) would be worth 500 at the merchant. Pieces still at +0 when the arnebia runs out stay with the
payer and are finished at the next Start. A payer whose class the bot doesn't know yet (Character,
Scan now) buys nothing until you scan it or choose the piece.

The lap's place is saved after every step, and each action is noted just before its last choice: a
stop in between (Stop, a lost game) is settled from what the bag and the storage show at the next
start, so no piece bought is ever forgotten. **Stop** stops the transfer, between two halves too, and
**Start** carries on where it was. When the merchant says it sells no more for now, the payer goes on
half an hour later (at most four times in a row). While the character whose turn it is can't be logged in
(it is in another game, or another character of the account is on its server), the transfer waits and says
why, up to 15 minutes; then it stops, and **Start** carries on where it was.

The Soul Storehouse has 30 places, your account's own pieces included. When it is full, the bot says so
and the pieces that didn't fit wait in the payer's bag for the next lap; from then on a lap buys no
more pieces than there are free places. Free some places there to move more at once.

## Walking

Run, Walk to a dungeon or map (Ctrl+W):

- **Dungeon entrance:** the dungeons whose entrance NPC the bot knows (a teleport circle or the NPC
  at the cave mouth). It walks up to the NPC and, if you like, opens its menu so you choose.
- **Map:** any map of the open world (the ones you can walk to and back from; closed maps and the
  maps inside dungeons aren't listed), or a cell on it. A cell inside a danger zone is reached only
  when you are protected there (see "Danger zones").

If the walk gets stuck, the bot says which spot it couldn't reach and where the character is.

**Show the route** writes the way from where you stand into the box below the lists, before you
press Go. It says "Working out the route..." and moves the focus to the box when the route is there,
unless you have gone elsewhere; then it reads you the first line. The route comes from the same
calculation as the walk, with your Travel settings and what the game says of your bag, arnebia and
teleport skill. Under it are the things it counted ("Counted from your game") and the ones a setting
leaves out ("Not used, because ... is unticked"). When there is no way, it says so. If another
character has come into that game since, the first line names it, and Go starts nothing until yours
is back. What only the trip can show, such as a stone still recharging, isn't in the route. Not
tested in the game yet.

The whole way it rides your fastest Swift fusion beast, in towns and through monster ground alike,
and it doesn't stop to fight; potions still keep your HP up. Pause stops it.

A Mage or an Elf also casts its teleport skill when that is the shorter way (an Elf's Elven
Teleportation to West Sealing Tower lands near White Bone Cave, for example): it gets off the beast,
casts, and gets back on. Short of MP, it drinks a blue potion first. A monster attacking right then
is fought first, since a hit breaks the cast. To walk instead, untick "Use the class's teleport
skill (Mage, Elf)" on the Travel page of Advanced settings.

### The game's follow key

Tick **Follow key walks with the movement keys** under **Character → Settings → Fighting** (unticked by default), and the game's follow key walks your character with your movement keys instead: one press walks to the selected target, two presses follow it. Press a movement key to stop. While you hold Shift, Ctrl or Alt, the walk lets go of its keys and waits, then goes on. The way goes round walls, NPCs and other players, the walk ends when you change maps, and nothing is fought on the way.

It works while Uncle Farmer is open and no bot runs in that game. Otherwise the key does what it always does.

### Polson Wetland and its poison

Polson Wetland's poisoned ground hurts anyone on it, all over the map: each pulse takes 45% of the
maximum HP, and they can come in bursts. Only the General talent Poison Immunity or a fusion beast
(any kind) protects from it. Without the talent:

- A trip that would only cross it on the way somewhere else, with another way round (from Giant rock
  City to Underwater World, Crystal Palace or Marion Sea, say, where the shortest way is an airship and
  then the wetland), goes round it when you have no fusion beast to get on.
- A trip through it (the only way to the Underground Water Cave and the sailing port beyond) gets on
  a fusion beast before stepping in and stays on it all the way across, without stopping to fight.
  Your fastest Swift beast goes on first, else your strongest Fierce one, whatever your travel beast
  setting says. If no beast will go on, it waits out a fight that just ended; if there's still none,
  the run stops before the step in, and the log says why. With too little fusion power to get
  across, it waits at the door until there is enough.
- A Walk to that ends there gets on a beast at the door, waiting up to 30 seconds for one. With none
  it goes in on foot and says so. A script's `travel` there goes too, and says once that Poison
  Immunity isn't activated.
- Following or coming to a player, the bot doesn't go to them there: it waits at a door. A message's
  `home` to a farm that began there stops at a door too, and tells them why.
- No teleport skill is cast from that ground, and getting unstuck never pushes into it.
- Leaving Polson Wetland is never refused.

**Farming Polson Wetland** needs Poison Immunity, and then it is like any other map, or a usable
Fierce beast in "Fight as fusion beast" ("auto" takes your strongest). A Swift beast protects too,
but your skills are off on it, so the bot doesn't farm on one. With neither, the farm is refused
once and the plan goes on with its other spots. If there is nothing else to farm, the run stops
where it is, and a character chain leaves that character out this time. If the talents can't be
read, the talent counts as off.

With a beast, the bot stops at the door (Fertile Wilds, the sailing port or the water cave) with the
beast off until the fusion power is back at the "Go back into a zone" line, or more when the farm is
far from a door. After 20 quiet seconds it puts the beast on, brings HP up to 95% and goes in. It
walks out with the beast on, to Fertile Wilds or the sailing port, when the power falls to the
"Leave a zone" line (earlier when the door is far), before a `wait`, and at the end of the farm.
Both lines are described under "Danger zones"; this map uses them whether the box there is ticked or
not.

If the beast is lost or the talent turned off inside, the bot uses the hearthstone if you allow it
(see "Teleport stones and the hearthstone"), else gets on a beast and walks out. If it can't get
out, the run stops and leaves the character to you. A death there comes back in the city. After Stop
the bot moves nothing, and tells you how many minutes the beast still lasts.

### Lava

The volcanic caves' lava lake and magma can be walked on, but a character standing in them loses HP.
The bot treats them as walls: it walks, stands and fights only on the islands and bridges. A monster
out in the lava is fought from the shore when it is within your attack's reach, and left alone when
it isn't. On the two maps where lava is the only way between parts of the map (Deep underground and
Demon Castle), it stays walkable. The lava lake of the volcanic cave is also one of the danger zones
below.

### Danger zones

Three places take 45% of the maximum HP at every pulse, and the pulses can come in bursts: the
Poison Swamp of Margit Rainforest, the lava lake of the volcanic cave and the bonfire in the
courtyard of Black Forest. The bot treats them as walls, with one cell more around the swamp and the
bonfire. It doesn't patrol or travel through them, doesn't leap or charge next to them, and leaves a
monster deep inside one alone. Following or coming to a player who stands in one, it waits at the
edge. If a game update moves a zone, the bot says the zone's data doesn't match the map and ignores
that zone.

A character can still end up in one, by a teleport, a monster's pull or a step of your own. The bot
says so and walks it out the shortest way. If walking fails, it uses the hearthstone, but only with
"Use teleport stones and the hearthstone from the bag in routes and when stuck" ticked (Advanced,
Travel; it is unticked until you tick it). If neither works, the run ends and the character is left
to you. After a death in a zone it never comes back on the spot. When you press Stop inside, the bot
moves nothing, so leave the zone yourself. It tells you how many minutes a fusion beast still lasts.

**Farming inside a zone** is off by default. To allow it, tick "Farm inside poison, lava and fire
zones when protected", in "Danger zones and Polson Wetland" on Advanced's Fighting tab. The bot then
goes in only when something protects the character: Poison Immunity in the Poison Swamp, or, in all
three, a usable Fierce beast in "Fight as fusion beast". Without protection it stays out and says
why once. Protection can end while the character is inside, and a burst can kill it before it gets
out.

Two numbers below the box set the visits made on a beast:

- "Leave a zone when fusion power drops to (under 10, at your own risk)": 6 to 90, 10 to start with.
  The beast comes off by itself at 0 and can't be put on again under 10.
- "Go back into a zone when fusion power is back to": 20 to 100, 100 to start with. It must be at
  least 10 above the other; if it isn't, OK raises it and a message says so.

With the talent, the bot goes in once HP is at 95% and nothing has taken any for 20 seconds, and
farms the swamp like other ground. With a beast it waits outside for the fusion power and a quiet
moment, puts the beast on, drinks red potions up to 95% HP and goes in. It walks out, beast on,
when:

- the fusion power reaches the leave line, or the beast is gone or about to expire;
- HP is under 60%;
- no monster has been in the zone for 45 seconds;
- a trip to town, a `wait` or the end of the farm comes.

Outside, the farm goes on while the power comes back. Until then the bot uses no beast that costs
fusion power. A treasure chest in the zone is opened like any other, unless there is a reason to
leave.

**Walk to** goes to a cell inside a zone only with the same box ticked and Poison Immunity (in the
swamp) or a fusion beast already on, with more power than the leave line. A Swift beast counts here.
If the protection goes on the way, it walks out and stops at the edge. Nothing watches the character
once Walk to has ended, so leave the zone yourself. A script's `go` and a message's `home` stop at
the edge.

## Several games at once

Only one Uncle Farmer runs per Windows session: starting it again brings the open window forward
instead of opening a second one. If that window can't be brought forward, a message says it is
already open: switch to it with Alt+Tab. If Uncle Farmer can't start, a message names the log to
read, `logs\bootup.log`. While it runs, it keeps your settings, plans, profiles, scripts, message
files and results open, so Windows refuses to delete or move them; close Uncle Farmer first if you
want to clean those files by hand.

Game, Open another game window (Ctrl+O), or just start Mist World again. The agent lets every copy
run, however many you open (each needs about 1 GB of memory). Each game window is named after its
character, such as "Mist World - YourName".

Choose a game in the Games list, choose its plan and press Start, then do the same for the next
game. Inside a game window, Pause starts and stops that game's bot. Run, Stop every bot
(Ctrl+Shift+S) stops them all.

## Schedules

Run, Schedules (Ctrl+Shift+H) starts a plan or script for a character at a set time: once (a date
and a time), every day, or on the days of the week you tick. The list shows each schedule, when it
runs next and whether it is on. Add is a button; Edit, Turn on or off, Delete and History are in the
selected schedule's menu (Applications key, Shift+F10, or right-click). Enter edits a schedule,
Delete deletes it after a question, Ctrl+Space turns it on or off and Ctrl+N adds one. Changes are
saved straight away, in `schedules.json` beside the settings (an update never replaces it). Entries
written by a newer version stay in the file, but this one doesn't run or show them.

When the plan or script of a schedule is deleted, the schedule is disabled, and its Next column says
"disabled: plan ... was deleted". Edit it and choose another in Action, and "Turned on" is ticked
again for you. A plan that is gone stays in that list as "(no longer exists)", so Edit never swaps
it for another by itself. See "Disabled items".

Besides plans and scripts, a schedule can run one Tools job, or a character's whole Before farming
or After farming list, on its own (the Tools and Triggers tabs of the schedule editor).

- A scheduled plan starts as the Start button would, in the game that character is logged in to:
  the same log, results, farming day and end place.
- Each time runs once. A time that came round while Uncle Farmer was closed, or while the schedule
  was off, is not made up for later: History says "missed".
- A schedule waits in the same way while another character of the account is in on that server, and
  says who it is. A server that doesn't answer is waited for, up to 6 hours and not past the day's stop.
  A login that fails for another reason is tried again 1, 3 and 5 minutes later, unless no other try can
  work, such as a refused password. Stop cancels these waits. History then says "error" and why.
- One run per game. If the character's game is busy with another run (yours, or another
  schedule's) or isn't open, the schedule waits up to 15 minutes and then gives that time up
  ("skipped", with why). A run already going is never stopped for a schedule.
- History keeps when each time was due, when it started and how it ended: finished, stopped, or
  an error, with the reason and the run's results line.

## Results

Run, Results (Ctrl+R) shows what each character earned farming: time and kills, contribution,
experience and levels, arnebia, every shard picked up (with its Shard Broker value, and how many of
it were thrown away, sold or put into the storehouse), other items picked up, what was bought or
taken out of the storehouse, and the potions used. It covers the current run (or the last one),
today, yesterday, a day you pick from the Day list (each date with its weekday and how many days
ago it was), the last 7 or 30 days, or all time.

**Skills used** lists every skill the character cast: how many times, its damage and share of all
your skills' damage, its critical hits and misses, and what it healed, the most damage first. For
classes that heal (Priests and Sorcerers, for example), **Healing** says how much your own healing
skills healed you, your pet and anyone else; potions aren't counted there. Skills and healing are
counted from version 1.0.5 on, and older runs say they weren't counted.

For a run it shows **Time used** (farming time, hours:minutes; a pause or a job on the way is not
counted) and **Time remaining** until the run ends by itself: the plan's time limit, its stop time
or the daily stop, whichever comes first. These are clock times, so a pause doesn't move them (a
plan's time limit counts from the start, pauses included). With none of them set it says so. A
finished run shows its time used and 00:00 remaining. Both update while the window is open.

It also shows the money: **Earnings so far** (arnebia picked up or got from selling, including the
run's own Sell shards and Clean bag jobs), **Total expenses** (what the bot bought at shops during the
run, at the shops' fixed prices, including supplies the run bought by itself just before or after
farming, but not a Restocking supplies started from the Tools menu) and **Net earnings** (the one
less the other). Items used up or taken out of the storehouse cost nothing there, since they may
have been made, given or won: Results lists how many were used, without a price. "Arnebia paid out
while farming" is everything that left the bag on the farm, travel fares included; fares are not
expenses. Results saved by earlier versions are shown the same way, from the purchases they
recorded; runs saved by much older versions kept only the bag's net arnebia change, and their
earnings are counted from that.

Only farming counts there. Show can switch to the Gem Maker, Equipment Enhancer and chores instead:
what each of them made, used and cost, kept apart because shards made into gems are not loot. Those
jobs are kept apart inside a farming run too (chores before farming, `gem_maker` in a script).
While a run is paused nothing is counted: what you kill or pick up by hand is yours, not the bot's.

It also shows the fight itself, from the game's own hit reports: damage given and received, hits
and misses, critical hits and defence breaks (with the best and the last of each), the best normal
hit, the last monster killed, and the monsters that hurt you most. Anything the game did not report
is shown as `null`. These numbers need agent 28 or newer, like the crit-timed combos.

What the After farming list, or a script's `on_stop` block, sells or stores of the shards a farm picked up
is counted in that farm's results.

When a run farmed two maps or more, its results add a Map by map part: for each map the time
farmed there, kills and kills an hour, the arnebia and shards gained, the chests opened and the
deaths. A day's or week's results add the maps up the same way.

When a run farmed inside a danger zone or Polson Wetland, its results add a line such as "Danger
zones: 3 entries, 00:12 inside, left once for low fusion power". Results saved by earlier versions
don't have it. A run carried on after an interruption is shown whole, its parts added up.

Shift+Pause speaks a one-line summary of the game in front, from anywhere, and Ctrl+Shift+R in Uncle
Farmer speaks it for the game selected in the Games list. When a run ends one short line is spoken;
Settings can add a line every few minutes, or turn it off. The summary starts with how long the
character has farmed and how much of today's drop time is left, then kills, the chests opened and
the visits to danger zones if there were any, contribution, experience and any level ups, for
example "farmed 2 h 15 min, drop time left 3 h 20 min, 340 kills, 4,183 contribution, 12,000
experience". The drop time is left out until the game has shown the character sheet. Damage and loot
are in the Results window. The records are in the results folder, one file per character. While a
run is going, what it has earned so far is saved there every couple of minutes in a file ending in
`.running`. If the program or the computer stops, the next start adds it to the character's results.

## Keyboard shortcuts

File, Keyboard shortcuts lists every action of the menus, with its keys and where they work: only in
Uncle Farmer, in Uncle Farmer and in the games only, or everywhere (even in the game and in any other
program). Select one, type its keys in Keys (Ctrl+Shift+R, F7, Shift+Pause; empty for none) and
choose Works, or press "Press the keys..." and press them; Escape there changes nothing. The Note
says what to know about the keys chosen. "Default for this one" and "All the defaults" put the bot's
keys back. Nothing is kept until Save. Out of the box Pause and Shift+Pause work everywhere and the
rest only in Uncle Farmer.

The same settings are in `shortcuts.txt` beside `settings.json`, one line an action (`game_next =
F11 = games`; `global`, `games`, `inapp`, or `none` for no key). A line that can't be used is said
in the Log tab at start, and that action keeps its default. Your own comments (lines that start with
`#`), blank lines and lines that can't be used stay in the file when you save from the window. When
an action is named twice, the last line counts.

Rules: a letter, digit, Space, arrow or Insert/Delete/Home/End/PageUp/PageDown needs Ctrl; F1 to F24
and Pause can be used alone; Ctrl+Alt with a letter is refused (AltGr on many keyboards); Ctrl+C,
Ctrl+V, Ctrl+X, Ctrl+A, Ctrl+Z, Ctrl+Y, Ctrl+Insert, Ctrl+Tab, Ctrl+PageUp, Ctrl+PageDown, F10,
Shift+F10, Alt+F4 and Ctrl+F4 are kept for every window; two actions can't share a key.

A key that works everywhere is taken away from every other program while Uncle Farmer runs, NVDA and
the game included, so choose keys nothing else uses. When another program holds the key, Windows
refuses it and the Log tab says so. Such a key acts on the game in front when it is one of yours,
else on the game selected in the list. The Game menu's "Select the next game", "Select the previous
game", "Speak the selected game's status" and "Bring the selected game to the front" have no key
until you give them one. "Force-close this game" has none either. A key you give it asks the
question first, and a key that works in the games closes the game in front, so choose one you won't
press by accident.

## The game's own voice

While a bot runs, the game's speech is muted so you can use the computer (sounds still play): every
line, the combat announcer's damage numbers too, whichever voice the game uses (screen reader, SAPI
or its own voices). File, Settings, Speech and language chooses: while a bot runs, always,
never, or whenever its window isn't in front (each game talks only while its window is in front,
for playing with several games open). Character settings, Overview, "Mute this character's game's
own speech" can override it for one character.

By hand, Ctrl+M mutes the game selected in the Games list and Ctrl+U lets it talk again, each game
on its own (the Game menu also has Mute every game and Unmute every game). A run that ends keeps a
game muted if you muted it.

A game that is still starting may not take the command yet. Ctrl+M and Ctrl+U then say "The game's
sound isn't ready yet", and Uncle Farmer asks again every few seconds until the game takes what your
settings say. With "whenever its window isn't in front", a paused bot changes nothing: the game
talks only while its window is in front. If Uncle Farmer crashed or was closed by force and left a
game silent, it lets that game talk again at its next start, unless your settings keep it quiet or
you muted it yourself.

## Quick phrases and teammates

Quick phrases (Shift+1 to Shift+=, set up with Shift+Backspace): each character has its own. A
phrase starting with a code does something instead of chatting (see the game's help, "Quick Phrase
Controls"):

| Code | What it does |
| --- | --- |
| /6 | targets the next teammate on this map |
| /5 | targets what is attacking you |
| /4 | targets what is attacking your target |
| /3 | targets what your target attacks |
| /7, /8 | target the weakest teammate within 20 or 30 yards |
| /0, /1, /2 | set or cancel the team's navigation target |

At the start of a run the log lists what each of the character's phrases does (never the chat lines
themselves), and Character, Scan shows them. Codes the character has on no phrase (/6, /5, /4, and
/7 for a Priest, Sorceress or Witcher) go on EMPTY phrase slots only; a phrase with anything in it
is never changed (profile setting fill_empty_phrases). This needs the game restarted once so it
loads the new agent.

Finding and reaching teammates: the bot presses the /6 phrase to learn where a teammate it can't
see is on the map (the game answers with their position), and Shift+P teleports it to the team
leader: only on the same map, from further than 20 yards, once per about 50 seconds. `come` and
`follow` use both when the player they go to leads the team.

**Leading a team.** Character settings has a Team tab; nothing on it does anything until ticked, and
each character keeps its own choices. "Accept requests to join my team" lets in only the players you
allow (your trusted players, your friends in the game, or names and ids you type, where `Kim@S1`
counts on that server only); anyone else is left waiting and named once in the log. "Remove members
who go offline" checks each member with the game's info key (G) every few minutes, or only in towns,
and asks twice before removing one. The run can also hand the team over to the first player of your
list when it ends, create your team (with its name) when it starts, leave a team another player
leads, or stay in town managing the team after the run; a script does that with `manage_team`.
Handing over and staying are for a plan, a script that farms or the Dungeons tool, not for the other
tools. With both ticked, it stays only when nobody on the list is in the team. If another player
disbands the team or becomes its leader, the bot stops managing it and says so.

The same tab has Team Monster Hunting, which works only while a plan or script farms outside a
dungeon, never while following a player.

## Chat

Messages, Chat (Ctrl+T) reads and writes the game's chat while the bot farms, without the game's keys:
what you send goes through the game itself, as if typed there, so the bot's keys and your chat
never get in each other's way. Two tabs, as in the game (Ctrl+Tab moves between them):

**Channels**
- **Channel:** All, Team, Gang, Nearby, Map, Global, International, Private channel (the channel
  you joined in the game) and Notices (loot and events). Ctrl+1 to Ctrl+9 jump straight to one. A
  channel with new messages says how many.
- **Messages:** that channel's messages, newest last.
- **Message:** Enter sends it to the channel; the label says where it goes. In All it goes to the
  channel of the selected message, so you can answer whatever you are reading.

The game lets you be in several international rooms and several private channels at once. Each
gets its own line in the channel list, in place of International and Private channel, such as
"International: French" or "Private channel: room 136"; no line mixes the rooms. A room shows up once
the game has shown it, and by its name once you have switched to it in the game (until then by its
number). A message typed in a room's line goes into that room, whichever room the game has up, and
a reply goes back into the room of the message you answer. A room you switch away from stays
joined. Needs the agent that comes with this version: restart the game once after updating.

**Private chats** (private messages, one player to another)
- **People:** only the people you have talked with, the latest first, with how many new messages.
- **Messages:** your conversation with the person picked, both sides ("you: ..." for yours, also
  the ones you typed in the game itself).
- **Message:** Enter sends it to that person.
- **New chat with:** type a name or the player's id and press Enter, or pick one from its list (Alt+Down
  Arrow): the people you have talked with and the players in sight. A name works when the game has
  shown it since it was opened (in sight, in a channel you receive, messaged with you, or in your
  friends list once you opened that list, offline friends too); an id works for anyone.

In either tab, select a written line and press Enter, or choose "Private message to this player" in its
menu, to open your private conversation with that player. With more than one game open, each chat line
read aloud starts with the name of the character that received it.

The game sends private messages by id. People shows the name the game has shown since it opened, or
the one you typed; otherwise the last name Uncle Farmer saw for that id on that server, even in an
earlier session, and the number when there is none. The names are kept in
`profiles\_player_names.json`, on your PC only (ids, names and servers, never a message). They are
only shown: a kept name never decides who a message goes to or who is trusted, since a player may
have changed name. To forget them, close Uncle Farmer and delete the file.

**Voice messages.** Both tabs have the same two buttons beside Send. A voice message shows as "voice
message" in Messages; Play (Alt+Y), or Enter on it, plays it. Record voice (Alt+V) records from the
microphone the game uses; press it again (it now reads "Stop and send voice") to send what you said,
or press Escape to throw it away. The game takes voice messages only on Team and Gang and in private
chats, so on other channels the button says so.

It sounds better than the game's own recording: the low hum and the silence before and after are
taken out, a quiet or loud microphone comes out at an even level, and it is sent at twice the game's
quality, in the game's own sound format - so other players hear it in their normal game. The game
takes at most 20 seconds in one voice message, so a longer recording goes as several, of about the
same length (45 seconds: three of 15), one after the other, the way a long text goes in parts. A
recording stops by itself after 5 minutes. Voice needs agent 42: restart the game once after
updating.

The game's own auto-play has a fault: with two games open, one of them now and then starts playing
every voice message slow and deep, until it is closed. The agent mends that (agent 51). If you would
rather keep the deep voices, untick "Fix the speed of voice messages the game plays by itself" in
File, Settings, Speech and language: every open game plays as the game does at once, and ticking it
again mends them, no restart needed.

**Settings**
- **Read new messages:** only while the Chat window is open (to start with), always, or never; and
  which channels (Team, Gang and Nearby to start with).
- **Tones:** a private message to you plays a tone - one for your trusted players (the names and
  ids in Private messages), another for everyone else, so you know who it is before you look. Pick
  "No tone" for either. Private messages are read out as set in Private messages.
- **Times:** show the time after each message or not, with a 24-hour or 12-hour clock.

**Sending, and the game's limits.** The game takes one line every 2 seconds (3 on Global) - for
every channel and private message together - and drops a line sent sooner. So everything Uncle
Farmer sends (the Chat window, the auto replies, answers to trusted players) waits its turn as the
game allows, also after lines you type in the game itself, and a line the game dropped anyway is
sent again. A message longer than the game's 200 characters goes in parts, cut at a space, one after
the other.

Nothing is read out and no tone plays while that game's own window is in front.

**Replying.** In either chat tab, a message's menu (Applications key or Shift+F10) has Reply: the
text box gets the sender's `@name` in front, and the reply goes to that channel or conversation
even if you move to another one. Escape or Cancel reply leaves reply mode and keeps what you typed.

**Chat filters.** A message's menu also has "Add to filter list", which hides every message with
exactly that text, in every game's Chat window. "Chat filters" in either tab lists the hidden
messages and the rules; a rule matches the exact message, text it contains, or a pattern with `*`
and `?`, with or without matching case, and "Test filter" tries one on a sample. Changes there
count when you press Save. Filters only hide lines in the Chat window: speech, tones, voice
messages and private-message replies go on as before, and nothing is deleted.

Chat is never saved: it is kept in memory while Uncle Farmer runs, and gone when you close it.

## Private messages

Messages, Private messages (Ctrl+Shift+M). While a bot runs, strangers who message the character get
a few lines from your reply list at once (never the same line twice), then one goodbye line and
silence for an hour. One player never gets two automatic replies within 20 seconds. Edit the lines there; a few polite ones are there to start with. They are kept
in two text files, and notes of your own in those files (lines that start with `#`) stay there.
Write {name} in a line to put the player's name there ("Hi {name}, I'm away"); with "Call them by
their name" ticked, a line without {name} starts with their name ("Kim, I'm busy right now").

Trusted players can be listed by name or by the game's id, mixed ("Kim, 2001"): either works for
commands, team invites and being read out. An entry followed by `@` and a server, such as
`Kim@S1` or `2001@S2`, is trusted on that server only; names and ids you add get the server of the
character selected in the Games list. An entry without a server is trusted on every server, so add
the server to the ones you listed before.

While the game's own window is in front, you are in the game and read your messages there: Uncle
Farmer doesn't read them out or play a tone (they still show in its log and Chat window), and sends
no away note. Trusted players' commands still work then unless you untick "Take their commands while
the game window is in front". A trusted player never gets the strangers' replies.

Trusted players can send a command as the whole message: help, status, where, players (who is near,
nearest first; also "who"), pet (its HP and MP), results, today, bag, drop, pause, resume, stop,
start [plan], home, come, follow, unfollow, buff, add (take their team application), leader (make
them team leader), leave (also "quit" or "quit team"), mute, unmute, quit game (closes the game).
wait [minutes] (log out for a while, then back in; off unless ticked, see below). "help" answers
with the list; "help" and a command's name ("help follow") answers with what that command does.
"start" takes part of a plan's name when it fits only one; when it fits several, the answer lists
them and nothing starts. Their team invites are accepted; anyone else's are declined with Escape
while a bot runs. With "Accept their team invites" unticked, theirs are closed too, whether a bot
runs or not.

One action at a time: while one is under way (a wait, a walk home, come), another action is answered
"Busy, one command at a time. Still on: ...". Questions (status, where, results and so on) and stop,
pause, resume and quit game are always answered.

### wait

"wait 45" logs the character out for 45 minutes, then logs the same character back in, and the run
goes on where it was (the minutes logged out don't count in its results). "wait" alone waits the
minutes set in Private messages. It works only with "They may log me out for a while and back in
(wait)" ticked there; otherwise it answers "That command is turned off in Uncle Farmer's Private
messages settings."

The bot logs out as you would (the setting menu, F1, then Switch account) and back in with the
game's saved account, so the character must have been logged in once with Uncle Farmer open. While
logged out no private message reaches it. The Games list says "Logged out for a while" with the
minutes left, and the Pause button (F6) reads "Log back in now": press it to end the wait early.
Stop during the wait leaves the character logged out, and so does a trusted player's "stop". Other
commands are answered "Busy" until the wait is over. If logging back in fails five times, a minute
apart, the run stops.

When the minutes are over and another character of the account is in on that server, or the game window
is used for another character, your character stays logged out until it is free, however long that takes.
The Games list says what it waits for, and Stop ends the wait.

### come

Walk up to them. If they are one of the characters running in this Uncle Farmer, it knows where
they are and travels there; otherwise it looks where any of your games last saw them (up to 10
minutes ago).

Best: press E in the game (your location), copy it with Shift+C and send "come" followed by what
you copied. The bot reads the map and the x, y from it and walks to that spot. "come" followed by a
map's name works too. A farming run stops there, beside them, and waits; while following them it
just comes closer and keeps following.

### follow

Stay with them: catch up when they move off, fight what attacks, help with the monsters near them
that they are fighting, and go along when they change map (anywhere for our own characters, through
the exit they took for anyone else). A run that was going stops first. After a minute without any
sign of them it waits where it is, and teleports to the team leader (Shift+P) as soon as the game
allows. Only you or "unfollow" ends the follow.

"Following a leader", on the Team tab of Character settings, says how it follows:

- Its role: help the fights and heal (the default), heal only, which attacks nothing, not even what
  attacks it, or attack only.
- Whether it attacks monsters that come near the player before anyone hits them, and how near.
- Whether it helps with the team's fights. Unticked, it fights only what attacks it.
- How many tiles it keeps from the player (3). A character that heals keeps within its heal's reach
  minus 1 tile, whatever you set.
- Monsters it never attacks while following, by name.

A script can set the same for one follow: `follow Tank role=heal distance=6 skip="Bone Dragon"`.

With "Keep my distance while fighting a boss" ticked (Bosses tab), a character that fights from afar, or a
healer only, keeps those steps from a boss the team is on, and stays within its heals' reach of the player
where it can. A `come` still walks right up to the player.

While following, it casts no buffs (heals, shields and dispels still go). Send "buff" to have it
keep its buffs up for the rest of this follow, and "buff off" to stop again. Each new "follow"
starts with buffs off.

### unfollow

Stop following.

## Control by an AI assistant (MCP)

An AI assistant that supports MCP (the Model Context Protocol), such as Claude, can run Uncle Farmer
for you: start and stop plans, pause, run the Tools jobs, read the log, the game's state and the
results, write plans and scripts, change settings, schedules and the private-message lists, read
and send chat (in one international room or private channel too), and log the character out for a
while in the middle of a run and back in, as the private message wait does. It acts as if you had
done it, through the same code as the window.

It is off until you turn it on. In File, Settings, **Control**:

- "Let other programs on this computer control Uncle Farmer (MCP)" turns it on. Only programs of
  your own Windows account can connect, and they must know a secret Uncle Farmer makes up each time
  it starts.
- "Also let them send raw commands to the game agent" lets the assistant press keys, type and send
  any of the agent's commands in the game. Leave it off unless you need it.
- "Copy setup instructions for an AI assistant" copies a text with this copy's path and the
  commands to add it; paste it into your assistant. For Claude Code it is
  `claude mcp add uncle-farmer -- "<path to UncleFarmer.exe>" --mcp`.

The assistant starts `UncleFarmer.exe --mcp`, which has no window: it passes each request to the
open Uncle Farmer, and starts Uncle Farmer if it isn't open. While the setting is off, every request
is refused with a message saying where to turn it on.

Requests that spend arnebia, sell or throw away items, send chat or private messages, log the character out for a while, delete a plan,
a schedule or a keyboard profile, close games, reinstall the agent, install an update or close
Uncle Farmer only work when the assistant says it asked you first (confirm). So does a script it
sends to run that buys, sells, uses the market, transfers, chats, deposits, withdraws, uses an item
or runs one of those jobs; such a script starts only while the character it was meant for is still
the one logged in. Starting a plan or script also needs it when the login would put another character of
the account out of a game. The control switches, the game folder and the game account a character uses can
only be changed by you. A request with a misspelled or unknown setting name, or a value of the
wrong kind, is refused rather than guessed at, and a chat line is at most 300 characters on one
line. Every request is written to the day's log as "control by another program".

Besides the above, an assistant can set how a following character respawns, send it home (to where
the farm started, or with the hearthstone), list what a schedule can run, read and change Uncle
Farmer's keyboard shortcuts, save and delete Keyboard Manager profiles (for one character, its
class or everyone), move a character chain on to its next character or set its rows, and changing
the Autopilot's start choices keeps its daily schedule in step, as the window's Save does. It can
list and repair what a deletion disabled, and force-close a game that no longer answers.

### AI agents on the internet

Some agents don't run on your computer: ChatGPT, for example, connects from OpenAI's servers. They need
a web address that leads to Uncle Farmer. The group "AI agents on the internet" in File, Settings,
**Control** is for them. It is off until you turn it on, and it is separate from the switch above.

The address has to be https and has to pass everything on to a port of your computer (8765 unless
you change it). Tailscale Funnel does this:

1. Install Tailscale, sign in, and keep it running.
2. In the Control tab press **Find my Tailscale address**. It fills in the Web address field. If it
   finds nothing, type the address yourself, such as `https://mypc.example.ts.net`.
3. Press **Copy the Tailscale command** and run it in a terminal. It is `tailscale funnel --bg 8765`.
   The first time, Tailscale may give you a link where you allow Funnel for your account.
4. Tick **Let AI agents on the internet control Uncle Farmer** and press Save.
5. Add the server to the agent: the address with `/mcp` at the end, and OAuth as the sign-in.
   **Copy setup instructions for the agent** copies a text that says this, for an agent that can set
   itself up.
6. A page opens in your browser and asks for the access key. Press **Copy the access key** in the
   Control tab, paste it there and choose Allow. Uncle Farmer says which agent can now control it.

`tailscale serve` is not enough for an agent on the internet: it reaches only your own devices. It
does work for a program on another of your own computers.

In ChatGPT, OpenAI's instructions are: open chatgpt.com/plugins, press the plus button, choose Add
custom MCP server, type a name and the address, choose OAuth, create it, and then install the plugin.
Which plans allow it is up to OpenAI. Meta has not published how Muse connects to a server of your own,
and OpenAI doesn't say how Dots do it. If the app offers a remote MCP server with OAuth, or with
a key in a private field, use the address and the key above.

From the moment Funnel runs, anybody can reach the address. Without the key they get no further than
the page that asks for it. The key is as good as sitting at your computer's Uncle Farmer: paste it only
on that page or in a field for keys, never in a chat. **Disconnect every agent** ends all connections
and makes a new key. To close the address, run `tailscale funnel --https=443 off`.

Over the network an agent can do what an assistant on this computer can, except:

- send raw agent commands, or remove the agent;
- export or import plans and character settings, or choose the game folder;
- record from the microphone or send a voice message;
- change the trusted players, what happens after farming stops (such as shutting the computer down) or
  the update channel.

It doesn't get the e-mail address of a character's game account either. A tool that waits answers
after at most 45 seconds, because an agent gives a call up after about a minute. The lines in the
game's chat are written by other players, and an agent may take one for an instruction. The list
above is there for that reason, but an agent that was fooled could still sell items or write in the
chat, so turn the switch off when you don't use it.

This was tested with the official MCP client programs on one computer, over OAuth and with the key.
It was not tested with ChatGPT, Dots, Muse or through Funnel itself.

## Updates

When it starts, and again every 6 hours while it is open, Uncle Farmer asks its GitHub releases
page whether there is a newer version, and offers it with what changed; Help, Check for updates
asks at any time. If GitHub has been asked too often from your connection, it says when to try
again. The check while it is open says nothing when there is no new version, and it
waits to offer one until no bot is running and no dialog of Uncle Farmer's is open. Say yes and it downloads the
release, checks it, and restarts as the new version. If games are open, it asks first: the update
replaces the agent they have loaded, so press **OK** and it closes every Mist World window, then
updates; start the games again afterwards. The request carries nothing about you or your
game. Settings, Updater, "Look for a new version when Uncle Farmer starts" turns both checks
off; then it never goes online.

Settings, **Updater** holds everything about updates: this copy's version and where its updates
come from, the check at start, the release channel, "Offer version ... again" when you said no to
a release, and **Save and check for updates now**, which saves the settings and does what Help,
Check for updates does.

### Release channel

Settings, Updater, **Release channel** says where updates come from:

- **Master: stable releases** (the default, and what every copy used before the setting existed):
  the releases made by hand, the same ones the README links to.
- **Dev: development builds**: a build of the `dev` branch, made by GitHub each time it changes.
  It has the newest changes before they are a release, and it can break. Its version says it is a
  development build: 0.9.0-dev.57 is the 57th build, made after 0.9.0.

The choice is saved with the other settings and kept after a restart. Each channel only ever
offers its own builds: Master never offers a development build, and Dev never offers a stable
release. Going back from Dev to Master keeps your development build until a stable release newer
than it is out (Help, Check for updates says so); to go back at once, put a stable release's
UncleFarmer.exe in place of yours by hand.

### What an update leaves behind

An update is one file, the new UncleFarmer.exe, with a signature. Uncle Farmer downloads it into
the `update` folder beside the app and checks that signature: a file that isn't signed by this
project is deleted and never run. Then Uncle Farmer closes, a small helper puts the new exe in
place of the old one, and starts it. If the old one can't be replaced, it is kept, and Uncle
Farmer says so when it starts. The old exe, kept as UncleFarmer.exe.old during the update, is
removed at the next start, and the `update` folder is emptied. When an antivirus or Windows' Smart App
Control blocks the new file, Uncle Farmer says so: the update isn't installed, and your version still
works. Every step (the check, the
download, the signature, installing, cleaning) is written to `logs\updater\updater.log`.

You can also update by hand: close Uncle Farmer and the games, and put a newer UncleFarmer.exe
in place of yours. Either way your characters, plans, scripts, settings and logs stay as they are,
since a release never carries them.

## The game in another language

Uncle Farmer works with any of the game's language packs (language\lang.txt), not only English.
The game translates names and menus as they arrive; the bot reads the same language files the game
does and turns what it sees back into English, so it finds the same potions, skills, monsters,
pets and menus. The English it turns them into is the wording of the game's own **english** pack,
which renames some of the server's texts ("Shard Broker" for the server's "Shard Marketplace",
"Pet Bone Cookie" for "Bone Cookie"). Whatever a pack leaves untranslated is English already.
Players' names are never changed.

Pick the language in the game as usual; after changing it, restart the game.

## Contact

Help, Contact the developer shows the developer's email and Mastodon addresses, for questions
or ideas, with buttons to write an email or copy the address. Bugs are best
reported as a GitHub issue, so everyone can see the fix.

Help, Telegram updates channel opens the Telegram channel where every new version is announced
(https://t.me/+-SHI1xTKJugwMzQ5). The Contact the developer window has a button for it too.

Help, Prepare a report for the developers puts what is needed to look into a problem in one zip
file: choose today, the last 3 days or the last 7 days, then where to save it (the Desktop to start
with). It holds those days' logs and field logs, each character's log (only the lines of those
days), the start, close and update logs, the menus seen, the agent's own logs, your character
profiles, plans, scripts and settings. Every e-mail address in it is replaced with `<email>` and
your Windows user name in a path with `<user>`, and the agent's port files are never in it. The rest
is there as it is: your characters' names and ids, the players you trust, your saved replies, the
names of players seen in the logs, and the folders you set. Send that one file with your report
(Help, Contact the developer).

The field log (`logs\field-<day>.jsonl`) has a line for every skill cast (hits, critical hits,
damage, the rage or combos before it), every monster skill that struck you or your pet (which
monster, which skill, how far, the damage), and every walk that got stuck. Some monster skills hold
a character still for about 3 seconds (Pester, Scare, Sigh of Death) and the game shows it nowhere:
these lines tell such a stun from a wall.

Help, Donate has buttons to donate with PayPal (https://paypal.me/RefinnejLTD) or Ko-fi
(https://ko-fi.com/ernie96). Uncle Farmer stays free either way.

## Things to know

- If the bot says it can't find the game: other tools that clean the game's settings (such as
  mwMod) remove the agent line. Restart Uncle Farmer and press OK when it offers to reinstall the
  agent (or open File, Settings and press Install), then start the game again.
- Your character settings, plans, scripts and logs are stored in this folder (profiles, plans,
  scripts, logs). Copy them to keep a backup.
- Translations: copy `lang\unclefarmer.pot` to `lang\<language code>.po`, fill in the `msgstr`
  lines and run `uv run python -m unclefarmer --strings` to compile it. It then appears under Language in
  Settings.
- Urdu is provided as Roman Urdu in `lang\ur.po`: write it in Latin letters, not Nastaliq or other
  Arabic script. Uncle Farmer keeps wx in its English, left-to-right mode for it.
