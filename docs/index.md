# Rafael Romão's Keyboard Layout

A split keyboard layout optimized for Portuguese, English, working with numbers and software programming with VIM plugins.

To see the implementation of this keymap, using ZMK, check the [GitHub Repo](https://github.com/rafaelromao/keyboards).

There are two alpha layouts on the same 36 key positions: **Magic Romak**, the default, which most of this page describes, and **Magic Caster**, an alternative chosen when the firmware is built (`--layout caster`). Layers, combos, Vim mode, shortcuts and host integrations are shared. [Magic Caster](#magic-caster) lists what it changes, with its own diagrams, and [Layouts and Builds](#layouts-and-builds) explains how to build and flash either one.

# Overview

This keymap is the result of a few years of iterative improvements with my keyboard layout, targeting what is best for my workflows.

![img](img/diagrams/overview.png)

## My Keyboards

<table>
  <tr>
    <td><a href="https://github.com/rafaelromao/diamond">Diamond</a></td>
    <td><a href="https://github.com/rafaelromao/diamond">Wired Diamond</a></td>
    <td><a href="https://github.com/rafaelromao/diamond">Choc Diamond</a></td>
  </tr>
  <tr>
    <td><a href="img/builds/Diamond.jpeg"><img src="img/builds/Diamond.jpeg" width="150" /></a></td>
    <td><a href="img/builds/Wired%20Diamond.jpeg"><img src="img/builds/Wired%20Diamond.jpeg" width="150" /></a></td>
    <td><a href="img/builds/Choc%20Diamond.jpeg"><img src="img/builds/Choc%20Diamond.jpeg" width="150" /></a></td>
  </tr>
  <tr>
    <td><a href="https://github.com/rafaelromao/rommana-remix">Rommana Remix</a></td>
    <td><a href="https://github.com/AlaaSaadAbdo/Rommana">Wired Rommana</a></td>
    <td><a href="https://lowprokb.ca/collections/keyboards/products/corne-ish-zen">Corne-ish Zen</a></td>
  </tr>
  <tr>
    <td><a href="img/builds/Rommana.jpeg"><img src="img/builds/Rommana.jpeg" width="150" /></a></td>
    <td><a href="img/builds/Wired%20Rommana.jpeg"><img src="img/builds/Wired%20Rommana.jpeg" width="150" /></a></td>
    <td><a href="img/builds/Corne-ish%20Zen.jpeg"><img src="img/builds/Corne-ish%20Zen.jpeg" width="150" /></a></td>
  </tr>
  <tr>
    <td><a href="https://github.com/dixls/Dilemma-3mod">Dilemma</a></td>
    <td><a href="https://github.com/qmk/qmk_firmware/tree/master/keyboards/kprepublic/bm40hsrgb">BM40 (QMK)</a></td>
    <td><a href="https://github.com/qmk/qmk_firmware/tree/master/keyboards/xiudi/xd75">XD75 (QMK)</a></td>
  </tr>
  <tr>
    <td><a href="img/builds/Dilemma%2026.jpeg"><img src="img/builds/Dilemma%2026.jpeg" width="150" /></a></td>
    <td><a href="img/builds/BM40.jpg"><img src="img/builds/BM40.jpg" width="150" /></a></td>
    <td><a href="img/builds/XD75.jpeg"><img src="img/builds/XD75.jpeg" width="150" /></a></td>
  </tr>
</table>

# Directives

The following directives guided my choices when defining how this keymap should look:

## Ergonomics

**Split and Columnar Stagger**: This keymap is designed for ergonomic keyboards. This means split, wireless or not, and columnar stagger, with at least 4 columns and 3 rows, plus 2 thumb keys on each side. It is also implemented on top of ZMK, using features like home row mods, sticky shift on a thumb key, caps word, macros, adaptive keys, and plenty of layers and combos.

## Finger Effort

**No lateral movements or uncomfortable stretches**: The main objective of this keymap, and the keyboards I've built to use with it, is comfort when typing. Lateral movements with the pinky or index fingers are not comfortable for me, as well as using the pinky finger to reach keys in the top or bottom rows. As a result, such keys were removed and the keyboards, layout, and keymap evolved to have only 24 keys, in the format 1333+2.

## Ease of Use

**If it is frequent, it should be easy**: Symbols and commands that are frequently used should be easy to type. This also applies to sequences of symbols or commands. Combos and macros can be used to facilitate this. For example, a macro can be created to type `:%s/`, or a combo can be used to type `~/`.

## Handness

**Trackball in the left hand, heavy load in the right hand**: Although I'm not a left-handed person, I got used to using a Kensington Expert Mouse (actually a trackball) with my left hand, so my right hand is free most of the time to take notes, drink some coffee, or perform common actions, like copy and paste, using only the right side of the keyboard.

## Workflows

**English, but also Portuguese, plus VIM and Spreadsheets**: I type in English for at least a few hours per day, but Brazilian Portuguese is my home language, so I had to find, or design, an alpha layout that would work well for both languages. I also use VIM in all my editors (VSCode, IntelliJ, and Obsidian), so it also has a huge influence in this keymap. I don't code very often today, but I write some Java code eventually, so good bindings for IntelliJ are also important. And finally, spreadsheets should be easy to use, since I had to work with them for a significant portion of my week.

# Workflows

In the sections below, you can see my most common workflows and how this keymap is used for them.

## Typing

Typing is obviously the most basic function of any keyboard, and there should be no surprises here, but given the directives above, it's not that simple. This keymap uses the Magic Romak layout, which uses two alpha layers. Other features like adaptive and repeat keys, sticky shift, caps word, and sentence case will make the typing experience with this keymap pretty unique.

### Two Alpha Layers

The concept of two alpha layers for typing became famous with [Ben Vallack's](https://www.youtube.com/watch?v=dg2TT1OJlQs&list=PLCZYyvXAdQpsEWfa6OEBOhHn48SWgneoD) videos, which show the concept as an alternative for typing with tiny boards, in his case, with only 16 keys.

![img](img/diagrams/alphas.png)

This approach is based on the idea of using a sticky layer to get access to alphas that are least common, like q, z, and j, for example. The alpha layout is divided into two layers, and when tapping a home thumb key in the base layer, the secondary alpha layer is activated for one shot, which means the keyboard will return to the base layer automatically after the next key is released.

The alternative to this approach is using combos for these uncommon letters, but it only works when you have just a few of them, and it is far less fluid, which may break the typing flow or cause other problems like unintended triggers.

In practice, using a sticky layer is not much different than using a dead key. With a dead key, which is pretty common in Portuguese, we type `'` and then `a` to get `á`, for example. With two alpha layers, I can have a macro that produces `á` in the secondary alpha layer, so that to get `á`, I also have to tap just two keys. The first one would be the home thumb key that activates the secondary alpha layer, and the second one could be the same key used to type `a`. This familiarity with dead keys made the transition to two alpha layers pretty easy for me.

### Alpha Combos

![img](img/diagrams/alpha1.png)

All alphas moved to the secondary alpha layer are also available as combos in the base layer, but they are not usually used for typing, but for commands instead, like VIM bindings, for example.

### Magic Romak

[Romak](https://rafaelromao.github.io/romak) is an alpha layout designed from scratch to be easy to use for both English and Portuguese, aiming to minimize the use of the inner index columns and pinky keys. As a result, it became easy to port it to 24 keys, using two alpha layers. As a further enhancement, adaptive keys were used to make V and H easier to type in both languages, since V is more common in Portuguese while H is more common in English. The end result is [Magic Romak](https://rafaelromao.github.io/romak).

#### Adaptive Keys

Adaptive Keys send different outputs depending on the previously typed keycode. For example, if the last keycode is a vowel, it outputs V, but if the last keycode is a consonant, it outputs H.

The example above is exactly what the main Magic Key does in Magic Romak. This key replaces the H key in regular Romak and makes it easier to type most words containing V or H, since V is predominant after vowels while H is predominant after consonants.

In Magic Romak, there is also a Reversed Magic Key, which does the opposite, H after vowels and V after consonants. This key replaces the V key in regular Romak.

These Adaptive Keys are implemented using the [zmk-adaptive-key](https://github.com/urob/zmk-adaptive-key) module and can be found in some other places in this keymap to implement other smart behaviors, like the Alternate Repeat Key.

#### Repeat Keys

Repeat Key is [available in ZMK](https://zmk.dev/docs/keymaps/behaviors/key-repeat) as a behavior that repeats the last typed key or shortcut. It is super helpful to avoid [SFBs](https://semilin.github.io/blog/2023/layout_quality.html#h:e46323dd-62d8-4361-a0f9-039b31efe7aa) when typing words that contain repeated keys. But it can be made even more powerful if implemented as an adaptive key that will repeat the last key or shortcut by default, but produce another output when repeating the last one does not make sense. For example, if tapped after `I`, the repeat key will produce `'` instead. To see more about the Adaptive Repeat Key in this keymap, check the [Magic Romak](https://rafaelromao.github.io/romak) page.

#### Ç Extension

Cedilla `Ç` is pretty common in Portuguese, but it always comes before a vowel, usually `ã` or `õ`. Both are available as macros in the secondary alpha layer, as well as `ç`, so normally it would require two consecutive activations of the secondary alpha layer to type `çã` or `çõ`.

To avoid that, a third alpha layer, containing macros for these two accented vowels, is automatically activated for one shot after `ç`. This is what I call the *Ç Extension* layer. The keys for all other vowels are transparent in this layer, so it is still possible to type words like `açude` without any problem. For words like `açúcar`, on the other hand, a secondary activation of the secondary alpha layer would still be required.

![img](img/diagrams/cedil.png)

It is also quite common to have it followed by either `ão` or `ões`, so macros can be used to type these two sentences easier as ç extensions.

### Magic Caster

Magic Caster is the alternative alpha layout. It keeps the two alpha layers, the Ç extension, the magic and repeat keys, sticky shift, caps word, sentence case and every other layer of Magic Romak, and moves the letters. Romak stays the default: Caster is only built when asked for. The diagrams in this section are Caster's own; the other diagrams of this page are shared by both layouts.

![img](img/diagrams/caster/alphas.png)

Reading the two layers left to right (`H*` is the magic key, `V*` the reversed one):

| | Left hand | Right hand |
| --- | --- | --- |
| Alpha 1 | `g d l` / `c s t r` / `f m H*` | `p o u` / `n e a i` / `b , .` |
| Alpha 2 | `q qu x` / `y z w k` / `j ç V*` | `ã ó ú` / `õ é á í` / `ô ê â` |

#### Positional Mods

The home row keeps the Romak shape: Ctrl, Alt and Shift on `s t r` and, mirrored, `n e a` hold-tap to the same mods, and Gui sits on the bottom row (`f` and `m` hold Shift+Gui, `H*` and `b` hold Gui). The outer pinkies, `c` and `i`, hold the *shortcuts* layer. The mods are holds only: the letter is what a tap types.

![img](img/diagrams/caster/alpha1.png)

#### Alpha 2, Case and Ç

The thumbs of Alpha 2 are `'`, `_`, Space and the literal repeat. The shifted layer and the caps layers have their own copies of Alpha 2, so `Ç`, `Ã` and the other accents are capitalized the same way as in Romak.

![img](img/diagrams/caster/shifted.png)

After `ç`, the Ç extension is armed for one shot, but in Caster it only holds `ã` and `õ`, where Alpha 2 has them. Every other key falls through, so `açude` still types normally. Romak's `ão` and `ões` macros stay in Romak.

![img](img/diagrams/caster/cedil.png)

#### Letter Chords

Romak types its rare letters from combos. Caster has eight, on the same key pairs as Romak's, with the letters of its own layout:

| Keys | Types | Hold (the mods of its home-row keys) |
| --- | --- | --- |
| `d` + `l` | x | none |
| `t` + `r` | j | Shift+Alt |
| `m` + `H*` | v | none |
| `p` + `o` | q | none |
| `n` + `e` | k | Shift+Alt |
| `b` + `,` | z | none |
| `s` + `t` | w | Ctrl+Alt |
| `e` + `a` | y | Ctrl+Alt |

A chord fires when its keys go down within 30 ms, so a fast roll of the same two letters can type the chord's letter. The [chord report](https://github.com/rafaelromao/keyboards/blob/main/docs/magic-caster-chords.md) counts how often each pair appears in Portuguese and English text and lists what to change if one misfires; nothing was changed, because the owner's own rolls were not measured.

#### Alternate Repeat

The adaptive repeat key was measured, not guessed. [LayerBench](https://github.com/rafaelromao/layerbench) typed Portuguese and English news text on Magic Romak and on Caster with each candidate rule set, and the owner approved the **Conservative** set: after `a` the key types `h`, after `y` it types `c`, after a shifted `i` it types `'`, and everywhere else it repeats the last key, as in Romak. The accent-specific repeat and the `v`, `x`, `j` to Alpha 2 rules are shared and unchanged. The two larger sets, Balanced and Aggressive, add rules such as `r` to `l` and `l` to `h`: they lower some same-finger bigrams at the cost of effort, and whether they pay off depends on how a doubled `rr` or `ll` is typed. Conservative is the only set that is neutral or better either way. All the numbers, the rules that were not adopted and how to reproduce them are in the [benchmark](https://github.com/rafaelromao/keyboards/blob/main/docs/magic-caster-alt-repeat-benchmark.md).

#### Symbols

The *symbols* layer moves three keys: `;` is on the left pinky and holds *func*, `:` is on the right pinky and holds *macros*, and `@` moved to the top row. Underscore, which Romak also has on the right pinky of this layer, is only on Alpha 2. Everything else is where Romak has it.

![img](img/diagrams/caster/symbols.png)

#### MEHS and Editors

The *mehs* layer sends Meh and a letter, so on Caster each action is on the key of its letter. The editors bind chords by letter, so nothing changed on the host: the [editor keymaps](https://github.com/rafaelromao/keyboards/tree/main/editors) are the same for both layouts, and these diagrams show where each action sits on Caster.

![img](img/diagrams/caster/mehs.png)

![img](img/diagrams/caster/intellij.png)

![img](img/diagrams/caster/vscode.png)

![img](img/diagrams/caster/nvim.png)

![img](img/diagrams/caster/mehs_excalidraw.png)

#### VIM

The Vim *normal*, *visual* and *change* layers are shared. *replace* types the Caster letters, and in *insert* and *cmdline* the Ctrl+C layer-tap that sits on the key that types `c` in Romak sits on the keys that type `c` in Caster, the two pinkies.

![img](img/diagrams/caster/vim.png)

The complete Caster diagram, with every layer, is [here](img/diagrams/caster/all.png), next to the [overview](img/diagrams/caster/overview.png).

### Sticky Shift

*Sticky Shift*, also known as One Shot Shift, is a shift key that is activated by tapping, instead of holding. It works like a dead key: we tap it and the next key we tap will be capitalized. It is much more fluid and faster than holding shift down.

In this keymap, the Sticky Shift is present in a thumb key, on the right side of the board.

#### Shifted layers

Due to a limitation of ZMK, a *sticky layer* does not work well in conjunction with a *sticky shift*, so I had to use a layer to bypass this limitation. For capitalizing the *alpha1* layer, the regular *sticky shift* is used, but for capitalizing the *alpha2* layer, I used a separate layer where all alphas are already capitalized. This was also necessary to implement some other capitalization behaviors, like CAPS word and CAPS LINE.

![img](img/diagrams/shifted.png)

### CAPS word and CAPS LINE

*CAPS word* is a behavior that works like traditional Caps Lock, but it will be automatically deactivated when the current word ends. It can be activated by double-tapping the Sticky Shift key.

*CAPS LINE* is between *CAPS word* and the traditional Caps Lock, since it will also be automatically deactivated but only when the current line ends, usually with the Return key. It is activated tapping the Repeat key after the Sticky Shift key.

### Punctuation

`.` and `,` are available in the base layer, while `?`, `!`, and `:` are easily reachable in the *symbols* layer, accessed only with the right hand. `;` is available in a combo of `,` and `.`.
There are also combos in the secondary alpha layer for `?`, `!`, and `-`, and `_` is on one of its thumb keys. Brackets are available in the *numbers* layer. More on that later.

### Sentence Case

*Sentence Case* is a feature that automatically capitalizes the next word after `space` if it is preceded by `.`, `?`, or `!`. If the *Sticky Shift* is tapped after this `space`, it will be ignored. This feature makes it much easier to start new sentences and reduces the use of the *Sticky Shift* key a lot. The standalone [Sentence Case module](https://github.com/rafaelromao/zmk-sentence-case) supplies `&sentence_space` in place of `&kp SPACE`: punctuation must be within 2 seconds, and its lazy, letter-only one-shot shift expires after 1 second. No sentence-case layer is needed, and accented sentence starts still use the existing shifted-accent macros.

A number typed right after that `space`, from the *numbers* layer or *Num Word*, is typed as a number and ends the sentence case, so the word after it is not capitalized.

## Numbers

The *numbers* layer contains not only numbers but also some symbols commonly used along with numbers.

![img](img/diagrams/numbers.png)

### NumPad

Numbers are arranged as a classic numpad, with 0 in the thumb. It might not be the optimal configuration, considering which numbers are the most frequent, but it allows me to use my 20+ years of muscle memory.

The *numbers* layer can be toggled on permanently using the *toggles* layer.

### NumWord

NumWord, a.k.a. *auto-layer numbers*, is a smart behavior that allows me to type a sequence of numbers and automatically return to the base layer after pressing a word-breaking key, like space or enter.

It is triggered using a combo in the base layer, so it is quite fast to activate.

### Brackets

Brackets are commonly used for two different workflows: working with numbers and programming. Placing them on the left side of the *numbers* layer makes it easier to work with spreadsheets.

### Math Operators

Math Operators must be easily accessible from the *numbers* layer, and I find it particularly helpful if I can do it using only my right hand, so I put them on the right side of my *symbols* layer.

![img](img/diagrams/symbols.png)

### Currencies

In the *symbols* layer, there are also combos to type the 3 most common currency symbols for me, `R$`, `US$`, and `€`, as well as their nominal versions, `BRL`, `USD`, and `EUR` by holding the same combos.

## Shortcuts

### Home Row Mods

![img](img/diagrams/alpha1.png)

[Home Row Mods](https://precondition.github.io/home-row-mods) are well known by most keyboard enthusiasts and are also available in this keymap. Their disposition is: Ctrl, Alt, and Shift in the home row, and Gui (Command / Super) in the bottom row index key, mirrored on the right side.

To make combinations of Ctrl, Alt, and/or Shift with Gui easier, Shift + Gui is placed in the middle and ring fingers on the left side.

### Meh and Hyper

Meh and Hyper are special modifiers, triggered by the combination of three or four of them: Meh = Ctrl + Alt + Shift, and Hyper: Meh + Gui (Command / Windows).

Meh can be triggered by holding the 3 mods in the home row, while holding the 3 equivalent keys in the bottom row will trigger Hyper.

Meh and Hyper shortcuts are mapped in software to make custom actions easier to trigger and memorize.

In some cases, a lot of consecutive uses of Mehs and Hyper shortcuts are necessary, and for this reason, there is a *mehs* layer that can be toggled on as well.

![img](img/diagrams/mehs.png)

In this layer, or while holding *meh* in the base layer, accessing the Hyper version of the shortcut is as simple as holding a thumb key before pressing it.

![img](img/diagrams/meh-morphs.png)

Between shortcuts there is often a word to type, and leaving the *mehs* layer for that would mean toggling it off and on again. Tapping either outer thumb (the ones that hold *nav* and *media*, which they still do) turns on a copy of the base layer above *mehs*, as an auto-layer. It types normally, with every combo of the base layer and the *symbols*, *numbers*, *nav* and *media* layers one hold away, and it turns itself off on Esc, back into *mehs* (Enter does not end it). On the right side of the layer, the o + u combo is Backspace, so correcting a typo does not end the copy.

### Common Apps Shortcuts

Holding any pinky opens the *shortcuts* layer, which gives access to common shortcuts like opening the file explorer, taking a screenshot, and managing zoom and tabs in a browser. This works in the VIM *normal* layer too.

In ZMK and QMK, while *shortcuts* is active, tap a pinky to arm the *base* layer for one key. You can release the pinkies, hold a modifier, then press the letter: modifier presses do not spend BASE, and it stays active until the letter is released. BASE keeps the same mods as the base layout on either OS: Ctrl on N/E and Shift+GUI on F/C.

![img](img/diagrams/shortcuts.png)

### Common Shortcuts Combos

Common shortcuts can also be activated using combos, in most layers. These combos are designed to be easy to trigger and hard to misfire.

They allow actions like copy, paste, select all, enter, tab, among others.

![img](img/diagrams/shortcutcombos.png)

### Navigation Shortcuts

There are some special navigation shortcuts, available in the *nav* layer to allow me to use the arrow keys along with them.

![img](img/diagrams/nav.png)

The first one is usually known as swapper, and it allows switching between the current running apps. The actual implementation depends on the Operating System. For example, in MacOS, I use Raycast's *Switch to Windows* function to implement this functionality.

The second navigation shortcut allows me to open a new app by searching for its name. I also use Raycast to implement it in MacOS.

The third navigation shortcut depends on the context of the currently running app. It will list the currently open files or tabs and allow me to search and switch between them. It is implemented for apps like Brave, VS Code, IntelliJ, and Obsidian.

There is also a shortcut to open the system menu.

### Shortcut Redirection

Whenever possible, I use the standard shortcuts in my keyboards, but in some cases, it is necessary to send a different shortcut to the host, intercept it with some software, and redirect it using a different shortcut to the target app.

In MacOS, I use a combination of [Hammerspoon](https://www.hammerspoon.org/) and [Better Touch Tool](https://folivora.ai/) to intercept the shortcuts sent by my keyboards to the host. Linux and Windows are less used, so I only map a few shortcuts there.

### Leader Key

*Leader Key* is available through an external module, [zmk-leader-key](https://github.com/urob/zmk-leader-key), and allows macros to be triggered through a sequence of keystrokes.

The *Leader Key* is placed in the *shortcuts* layer.

![img](img/diagrams/shortcuts.png)

## Toggles

From the *shortcuts* layer, the *toggles* layer can be activated. It allows some layers to be toggled on permanently, like the *numbers*, *nav*, and *media* layers.

Here we also have convenient shortcuts to *lock* the computer or put it to *sleep*, as well as *Bluetooth* controls, *num lock* and *caps lock*.

![img](img/diagrams/toggles.png)

## Macros

There is a *macros* layer dedicated to Macros, which will give access to recurrent text blocks and commands.

![img](img/diagrams/macros.png)

## Navigation

Arrow keys are available in the 4 home row keys on the right side, in the *navigation* layer, in a VIM style. Del, Home, End, and Tab complement the right side of this layer.

![img](img/diagrams/nav.png)

The *navigation* layer can also be toggled on permanently using the *toggles* layer.

### One Shot Modified Numbers

In the *nav* layer, holding the modifier keys work as expected, and they are normally used for Window Management along with arrow key, but if I tap them instead, it will activate the tapped mod for one shot, along with the *numbers* layer, also for one shot. This means, for example, that if I hold the *nav* layer activation key, tap `Command` and then the key where `4` would be in my *numbers* layer, it will send `LG(4)`. This is quite useful for fast tool window activation, in IDEs, or workspace navigation.

![img](img/diagrams/nav.png)
![img](img/diagrams/numbers.png)

#### Navigation Combos

All navigation bindings can be activated from any layer using the same key combined with the right home thumb key.

![img](img/diagrams/navcombos.png)

### Window Management

Window Management is performed using a combination of modifiers and navigation keys, so there is no need for custom shortcut bindings. The combination of modifiers was selected based on how easy they become to activate, and sometimes holding more than one modifier key is actually easier than holding a single one.

![img](img/diagrams/window.png)

### Text Navigation

Text Navigation is an extremely important workflow. Navigating between words, selecting a whole word or line, and having a consistent way to do it in any OS is key. For that reason, there is a dedicated layer for that. Holding the pinky key while on the Navigation layer will activate it and send the appropriate shortcut for the desired action.

![img](img/diagrams/text.png)

#### Sticky Mods

The same modifiers available as home how mods are activation in the *func* layer, but in their *sticky* version. It makes the use of modified function keys easier, and they also work as standard modifiers when held.

### Mouse Emulation

On the left side of the *media* layer, I can control the mouse movement, scroll, and clicks.

![img](img/diagrams/media.png)

#### Mouse Emulation Combos

In the *media* layer, the clicks are also available as combos on the right hand: the middle and index fingers together for the left click, and the middle and ring fingers for the right click.

### Media Controls

On the right side of the *media* layer, I have my media controls, which include custom shortcuts to toggle my Microphone and Camera during calls and also to Raise My Hand. These shortcuts are mapped in software to both Google Meet and Microsoft Teams, using [Better Touch Tool](https://folivora.ai/).

## Programming

Most of my keymap was designed to allow an easy workflow for programming, with languages like Java and Elixir.

![img](img/diagrams/numbers.png)
![img](img/diagrams/symbols.png)

### Brackets

On the left side of my *numbers* layer, I have parentheses, square brackets, and curly braces, and there are many optimizations on how they can be used, like:
- Holding any of them will append it to the current line.
- There are combos for inserting and appending bracket pairs.
- There is also a combo to append an open curly brace in the end of the line and them break the line.

### Semicolon

Semicolon is extremely important in C-like languages, and it is available as a primary combo in the base layer, tapping both comma and dot at the same time.

Holding these two keys will append it to the current line, which also works in the *numbers* layer.

### Conditional Operators

On the left side of the *numbers* layer are the two symbols used for conditional operators, `&` and `|`. Combing the keys that type them with their neighbor key will add a pair of these symbols instead. Holding the combo will append the pair to the current line.

### Strings

Quotes are available on the left side of the *symbols* layer, along with other text related symbols, like `"""`, used to delimit text blocks in Java.

![img](img/diagrams/symbols.png)

### Ligatures

A lot of common programming ligatures are also available as combos, like `==`, `!=`, `->`, `=>`, `::`, `|>`, `<-`, `${`, `#{`, and `%{`.

![img](img/diagrams/symbols.png)

### Markdown

Symbols used in markdown notation, like `#`, and ` ``` `, are also present in the *symbols* layer.

Macros are used to complement, typing symbols like `- [ ] ` and `[[]]`, commonly used in Obsidian notes.

### Function Keys

![img](img/diagrams/functions.png)

Function keys are commonly used for debugging, and they are available in a dedicated layer, but since most IDE shortcuts will be mapped to Meh and Hyper shortcuts, function keys are rarely necessary in my workflows.

### VIM

I have used VIM since 2017, and it is an essential plugin for all my text editors.

### VIM Mode

After a few years remapping my VIM bindings to work well with my alpha layout, I've decided to implement a VIM Mode into my keymap. It is composed by a set of layers that mimic the vim modes in the keyboard, so that it changes between VIM optimized layers, for normal and visual modes, for example, and typing layers, for insert mode.

The host tells the keyboard which mode I am in. It encodes the editor state as a small number and sends it inside the HID LED indicator report, using the *compose*, *kana* and *scroll lock* bits, which no operating system drives on its own. A listener in my keymap decodes that number and activates the matching layers. NUM LOCK and CAPS LOCK are deliberately left alone, because the operating system owns them, and a stray lock keypress would otherwise change my vim state.

This is done by [zmk-vim-mode](https://github.com/rafaelromao/zmk-vim-mode), a project of mine: a ZMK module with the listener, a daemon that runs on the host, and plugins for NeoVim, VSCode, Obsidian and IntelliJ. The plugins report the real mode from the editor itself, instead of guessing from the window title as my old scripts did, so the keyboard follows *normal*, *insert*, *visual* and *cmdline* exactly as they happen.

They also report a *raw* state, for the moments when my keys must reach the editor untouched: plugin windows where the letters are commands, like the dashboard or the file explorer, the terminal, and while a leader sequence is pending. Without it my normal layer would remap those letters and those windows would be unusable.

For the editors that report nothing, like an IDE without its plugin or vim over SSH, the host only says that a VIM-like editor is focused, and the keyboard infers the mode by itself, watching the keys I press, exactly as it always did. I call this *legacy mode*.

Entering and leaving it by hand is announced to the host with two chords: *Hyper+F20* when the combo turns it on, *Meh+Esc* when I leave it, with *cancel* or the leave combo. On Omarchy and macOS the enable chord follows an editor that reports its mode and otherwise falls back to legacy, so a plain terminal still shows *VIM*; the leave chord forces sticky off. Disabling hides the status bar indicator until vim mode is enabled again or a new Neovim process connects, which restores automatic tracking. Reconnecting the same Neovim process does not clear manual disable. The enable chord avoids Esc because macOS reserves Cmd+Opt+Esc for Force Quit and drops it before the host sees it, and avoids F13 because it is used for brightness control on my Mac.

In the *normal* layer, letters are replaced with commands, so shortcuts that need the plain letters, like Ctrl+D, use the same sequence: hold a pinky to open *shortcuts*, tap a pinky to arm BASE, then hold the modifier and press the letter. Releasing the first pinky does not cancel BASE, and modifier holds do not spend it. The one-shot base that follows `r`, `q` and `@` is unchanged.

The complete host transition contract and macOS validation handoff live in [zmk-vim-mode's state machine](https://github.com/rafaelromao/zmk-vim-mode/blob/main/docs/manual-state-machine.md).

![img](img/diagrams/vim.png)

In my *numbers* layer, I also have some combos to make it easier to move between rows and columns without changing the layer.

![img](img/diagrams/numbers.png)

In the *symbols* layer, many symbols were positioned considering how they are used in VIM. See the `^` and `$` as an example. They are positioned side by side, and holding or double-tapping `^` will actually type `0`, to allow easy transition between the two `beginning of line` options.

![img](img/diagrams/symbols.png)

And finally, there are a few macros defined specifically for VIM in my *macros* layer, also easy to trigger using only my right hand.

![img](img/diagrams/macros.png)

### Directory Navigation

In the *macros* layer, there are also some macros used to navigate directories in a terminal shell, like `~/`, `./` and `../`.

### IDEs

My most used shortcuts in IntelliJ IDEA and other IDEs were remapped to use Meh and Hyper shortcuts too.

`editors/` in this repo holds the real keymaps for VSCode, IntelliJ and Neovim, each with its own install script, so the layer actually does something once the firmware is flashed. See [editors/README.md](https://github.com/rafaelromao/keyboards/tree/main/editors) for the full mapping, the shortcuts it takes over, and where VSCode has no equivalent.

The diagrams below show what each editor binds, with that editor's names for the actions. A dashed key is a chord the editor leaves unbound, and an empty key is a chord no editor binds.

Each editor is installed with its own script:

```sh
cd editors
./vscode/install.sh
./intellij/install.sh
./nvim/install.sh
```

VS Code and IntelliJ are symlinked out of the repo, and Neovim gets a spec that points back into it, so editing a keymap there takes effect without reinstalling; they work on macOS and Linux.

#### IntelliJ

IntelliJ is the reference: the chords follow its actions, and its keymap binds every one of them.

![img](img/diagrams/intellij.png)

#### VS Code

In VS Code, each chord runs the nearest native command. Nothing native comes close to rebuild, analyze code, switch scheme, generate code or the bookmarks, so those are left unbound.

![img](img/diagrams/vscode.png)

#### Neovim

In Neovim, only the Meh chords are bound, because tmux cannot carry the Super bit that Hyper needs. Complete statement and AI chat have no Neovim equivalent, the debug keys need nvim-dap, and type match becomes omni-completion, which only works in insert mode.

![img](img/diagrams/nvim.png)

#### Excalidraw

In Excalidraw, the left-hand Meh chords of the *mehs* layer are the editor's one-key tool shortcuts, so a tool is one chord away while the layer stays on. The text tool is followed by words, and for them the typing copy above is a thumb tap away.

![img](img/diagrams/mehs_excalidraw.png)

# General

## Cancel

A combo with the 3 top row keys on the right side can be used anytime to cancel the active mode or layers and return to the base. When that includes VIM Mode, it tells the host too, so a VIM Mode entered by hand ends there as well.

## Bluetooth

Bluetooth controls are available in the *toggles* layer and allow swapping between profiles, returning to the first one, and clearing the current one.

![img](img/diagrams/toggles.png)

## Bootloader

Most of my boards have an easily accessible physical reset button, but not all of them. And even for those, sometimes it will be easier to use a shortcut to put the board in bootloader mode to update its keymap.

This bootloader shortcut must be available independently in both halves of the board and should not be easy to trigger by accident. It exists in two forms.

Each half has a key in a hard to reach position in the *toggles* layer:

![img](img/diagrams/toggles.png)

And each half has a combo — the ring finger on the top row together with the index finger on the bottom row — that works on almost every layer: all of them except *toggles*, which has the keys above, and the *mehs*, *func* and *macros* layers. Reaching the *toggles* layer is itself a chord away, and a board I want to reflash is often a board that is stuck in some state I would rather not have to navigate out of first, so this one works from nearly anywhere. The diagonal two-finger stretch is awkward enough that I never hit it while typing.

## Operating System

All shortcuts and macros in this keymap are Operating System aware. Every build targets Linux, which also covers Android and Windows, and macOS is the alternative. This used to be a compile-time choice, so each board had two firmwares; it is one now.

macOS is one key away. The *toggles* layer carries an *omarchy* and a *macos* key, and *macos* switches every shortcut to the Mac form without reflashing: `Ctrl+S` becomes `Cmd+S`, the cedilla goes from `AltGr+,` to a macOS dead key, word motions swap Ctrl for Alt, and so on. It is useful when the same keyboard follows me to a different machine, or when I pair a second Bluetooth profile with a Mac.

This is a mode, not a momentary layer, so it stays on until I press *omarchy*. It is held with ZMK's layer locking, which makes the firmware refuse every ordinary attempt to switch it off: *cancel*, the vim mode transitions, the number and caps word layers, and anything the host asks for all leave it alone. Deep sleep is disabled on the central for the same reason, since waking from it is really a reboot.

Better still, I usually do not have to say it at all. [zmk-os-detection](https://github.com/rafaelromao/zmk-os-detection) asks the host which operating system it is and sets the mode to match on connect, so plugging into a Mac is right the first time rather than the second. The two keys stay, because they are the answer when detection is wrong or silent — the module never contests a host it could not identify.

![img](img/diagrams/toggles.png)

## Tap, Hold, One Shot and Adaptive

The same four words describe what a key can do in both layouts:

- **Tap**: pressed and released quickly, it types its legend. A letter, a symbol, a combo output.
- **Hold**: kept down, it does something else, and the diagrams draw it under the legend. Home row mods hold Ctrl, Alt, Shift or Gui, a pinky opens *shortcuts*, and the thumbs open *nav*, *numbers*, *symbols* and *media*.
- **One shot**: it affects only the next key and then ends by itself. The thumb that taps *alpha2*, sticky shift, the Ç extension after `ç`, the one-shot base in *shortcuts*, and sentence case are all one shots; the diagrams mark them as *sticky*, *auto-sticky* or *auto-layer*.
- **Adaptive**: the output depends on what was typed before. In Alpha 1 the magic key types `h` or `v` (`H*` in Caster, in Romak the key that replaces `h`), the reversed magic key on Alpha 2 the other one, and the alternate repeat key repeats the last key unless a rule says otherwise.

The Alpha 1 thumbs are the same in both layouts: repeat and *nav* on the left outer thumb, Space and *numbers* on the left inner one, *alpha2* and *symbols* on the right inner one, sticky shift and *media* on the right outer one.

## Layouts and Builds

Romak is the default: a build without `--layout` is Romak, as it always was. `--layout caster` builds Magic Caster instead, for ZMK and QMK. Every firmware file is named after its layout, so the two never overwrite each other: `<name>-zmk.uf2` and `<name>-caster-zmk.uf2` for ZMK, `<board>_rafaelromao.hex` and `<board>_rafaelromao-caster.hex` for QMK, all in `build/artifacts`. Flashing is the same for both, with the same bootloader; flash both halves and the dongle with the same layout. The [readme](https://github.com/rafaelromao/keyboards#layouts-and-builds) has the commands.

What was checked, and what was not, is in the [validation report](https://github.com/rafaelromao/keyboards/blob/main/docs/magic-caster-validation.md): the fast contract tests, the native ZMK keymap test (taps and holds of every binding, and the focused scenarios), the QMK host tests and the firmware builds of each keyboard, for both layouts. Those are simulations and builds. Nothing was flashed or typed on a keyboard, and the report holds the checklist to run on real hardware, the keyboards that were not built and the limits of each test.

The [layer HUD](https://github.com/rafaelromao/zmk-layer-hud) needs nothing from the layout: the keyboard sends layer changes and key positions, never labels, and both layouts have the same layers, in the same order, with the same names (a test checks it; the HUD itself was not run on hardware). Drawing Caster's legends in the HUD needs a complete Caster drawing, which `draw --layout caster` leaves in `tmp/keymap-drawer-caster.yaml`; that is a setting of the HUD, recorded in the report as a downstream item.

# QMK

Two of my keyboards cannot run ZMK: the BM40 and the XD75 are wired ortholinear boards on an ATmega32U4. For them the same keymap is implemented in QMK, in the [qmk](https://github.com/rafaelromao/keyboards/tree/main/qmk) folder, as a QMK [External Userspace](https://docs.qmk.fm/newbs_external_userspace) that reads the layout from the same 36 positions the ZMK keymap in [zmk](https://github.com/rafaelromao/keyboards/tree/main/zmk) uses. QMK itself is a git submodule at `modules/qmk/qmk_firmware`, pinned to `0.34.4`, next to the ZMK one.

The two hands sit on the left and right blocks of the ortholinear grid, with the thumbs on the bottom row, so the extra columns and the fourth row of the XD75 are unused. Every layer, combo, tap-hold, macro, accent and adaptive key of the ZMK keymap is there, including vim mode, the MEHS layer and the MACROS layer. The layout needs the host on US-International with dead keys, like the ZMK one.

The [toolchain container](https://github.com/rafaelromao/keyboards#local-build) carries the QMK toolchain next to the ZMK one, so both boards build with the same [b](https://github.com/rafaelromao/keyboards/blob/main/scripts/b.sh) script as the ZMK boards, and `b all` includes them:

```bash
b bm40   # kprepublic/bm40hsrgb/rev1
b xd75   # xiudi/xd75; -p for a pristine build
```

Without that container, the [qmk](https://github.com/rafaelromao/keyboards/blob/main/scripts/qmk.sh) script builds them from the host with the official QMK CLI image, through podman and on the same modules volume: `scripts/qmk.sh bm40`, `scripts/qmk.sh xd75` or `scripts/qmk.sh all`.

The `.hex` files land in `build/artifacts/`, ready for `qmk flash` or QMK Toolbox. Both Romak firmwares fill about 95% (BM40) and 98% (XD75) of the 28 KB flash.

## Magic Caster on QMK

Both boards also build the Magic Caster layout, selected at build time: `b bm40 --layout caster`, `b xd75 --layout caster` or `scripts/qmk.sh all --layout caster`. It writes `*_rafaelromao-caster.hex` next to the Romak ones. The Caster tables live in `qmk/users/rafaelromao/definitions/layouts/caster.h` and the Romak ones in `layouts/romak.h`; everything else (layers, combo masks, tap-hold, smart layers, vim mode) is shared. Caster flash use is 95% (BM40) and 99% (XD75, 230 bytes free): the XD75 has little room left, and the documented cut order (MEHS, then vim mode, then the MACROS text macros) applies if it grows.

Where Caster differs from ZMK:

- **Case and shift layers are flags**: the shifted and caps copies of Alpha 2 and the Ç layer are state in QMK, as for Romak, so the Caster accents shift and capitalize from that state.
- **Layer-taps past the LT() limit**: the `;` pinky holds Functions and the `:` pinky holds Macros through the same stand-in layers and intercepted hold as the other FUN and MACROS keys. Their taps are basic-key carriers, so the `:` pinky types the Vim-aware colon from the intercept (`VIM_COLON`), and the typing copy of Symbols has the same key.
- **The bottom-right I**: QMK matches combos by keycode, so the second `I` pinky is a stand-in layer-tap (`LT(0, I)`) whose Shortcuts hold is intercepted. It types and holds like the ZMK key, but it cannot take part in the `right` and `comma_num` chords, as in ZMK.
- **Alpha 2 thumbs**: the literal repeat and the reversed magic key had no handler in QMK; Caster needs them, so the same handlers now also serve the Romak Alpha 2 keys.
- **Not changed**: the Romak ZMK keymap has `lt SHORTS D/I` on the bottom pinkies while the Romak QMK keymap has `Y` and `/`; Caster follows ZMK on both. Cancel does not leave the Macros layer in either firmware.

## What the QMK builds do not have

These are the parts of the ZMK keymap that have no counterpart in QMK, or that only make sense on the wireless boards:

- **Bluetooth, dongles and displays**: the toggles-layer Bluetooth keys are empty, and there is no battery reporting, deep sleep or dongle display.
- **Layer HUD**: nothing is signalled to the host over serial or Bluetooth, so the [layer HUD](https://github.com/rafaelromao/zmk-layer-hud) does not work with these boards.
- **Vim mode sync with the host**: the vim layers exist and the mode changes the keyboard infers from what it types (`i`, `a`, `o`, `v`, `:`, `Esc`, ...) all work, but the editor state is not read back from the host. Vim mode is turned on with the top-row ring+middle+index chord or its MACROS-layer twin, and off with the other MACROS-layer chord or cancel; num word keeps it. Neither is announced to the host.
- **Leader key**: not ported; its slot on the shortcuts layer is empty.
- **Meh + comma / Meh + dot**: always `Ctrl+Alt+Shift+,` and `Ctrl+Alt+Shift+.`, without the macOS variants.
- **Persistent layers**: the OS mode chosen on the toggles layer is kept until the board is unplugged, not stored.

And a few things work differently:

- **OS detection** uses QMK's USB fingerprinting. Linux is the default, macOS is detected or forced from the toggles layer, and a forced choice survives a later detection.
- **Mouse emulation** uses QMK's mouse keys instead of the ZMK pointing module, with QMK's acceleration curve.
- **One-shot timing**: sticky shift lasts 1.5 s and the sticky layers 1 s, as in ZMK; a pending sticky shift is spent by the next key press, so rolled keys behave the same way.
- **Home-row mods**: tap-preferred with a 250 ms tapping term, no permissive hold, as in ZMK. The symbol tap-holds and the Meh mod-taps use QMK's Flow Tap for the ZMK `require-prior-idle` behaviour.
