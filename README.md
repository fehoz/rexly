# rexly
rexly lets you try a Python regular expression against sample text and watch every match and capture group light up as you type.

## Start here

```
python3 app.py
```

Packaged release: fetch `rexly.pyz` from the Releases page and run `python3 rexly.pyz`.

The prerequisites are Python 3.8+ and its tkinter module. Python from python.org bundles Tk. For Debian-family Linux, the missing piece is installed through `sudo apt install python3-tk`.

The window opens with an example already loaded, an email-like pattern applied to two addresses and a pair of phone numbers, so you can see the colours straight away.

## The screen, top to bottom

1. **Pattern.** One line for the regular expression. Everything updates on each keystroke; there is no Run button.
2. **Flags.** Check boxes for Ignore case, Multiline, Dot matches newline, Verbose and ASCII. These map to Python's `re.I`, `re.M`, `re.S`, `re.X` and `re.A`.
3. **Sample text.** An editable box. Matches are shaded pale yellow. Inside each match, capture groups get their own colours: green for group 1, blue for group 2, orange for group 3, and so on, cycling after six.
4. **Match list.** One row per match with its character span, and nested rows for every group with the text it captured. Named groups show their name.
5. **Replace with.** A replacement template, with the substituted text shown in the grey box underneath.
6. **Status bar.** Match count, or the exact error message when your pattern does not compile.

## Reading the match list

Spans are written as start-end using zero-based character offsets, with the end exclusive, which is how Python's `match.span()` reports them. So `0-15` is the first fifteen characters.

A group that did not take part in the match, for example the unused side of an alternation or an optional group, is listed with a dash for its span and the text `(no match)`. That is different from a group that matched an empty string, which shows an empty text.

When a pattern could match an enormous number of times, rexly stops collecting at 500 and says so in the status bar. Highlighting and the list cover only those first 500.

## Substitution preview

The replacement uses Python syntax:

| Write | Meaning |
| --- | --- |
| `\1`, `\2` | The text of numbered groups |
| `\g<name>` | A named group |
| `\g<0>` or `\g<1>` | Whole match, or group by number |
| `\n` | A newline |
| `\\` | One literal backslash |

Try the starting example with a replacement of `\2/\1`. The preview shows `example/ada` for the first address. If the template mentions a group that does not exist, the grey box reports the error instead of guessing.

Nothing here changes your sample text; the preview is only a preview. To keep a result, select it in the grey box and copy it with your system's shortcut.

## Saved patterns

Press Save to store the current pattern together with which flags were ticked. Stored patterns show up in the drop-down at the top right, and choosing one restores both the pattern and its flags. Delete drops whichever saved pattern the drop-down is showing. Duplicates and empty patterns are not saved.

The list lives at `~/.config/rexly/patterns.json` on Linux and macOS, and in `%APPDATA%\rexly\patterns.json` on Windows. It is plain JSON, one object per entry, so you can edit it by hand or copy it to another machine. The sample text itself is not saved.

## Shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+S | Save the current pattern |
| Ctrl+L | Jump to the Pattern box |

## Patterns to try

| Goal | Pattern | Notes |
| --- | --- | --- |
| Dates like 2026-12-17 | `(\d{4})-(\d{2})-(\d{2})` | Three groups: year, month, day |
| Words in capitals | `\b[A-Z]{2,}\b` | Pair with Ignore case to see the difference |
| Lines starting with a hash | `^#.*$` | Needs Multiline ticked |
| Quoted strings | `"([^"]*)"` | Group 1 holds the text without quotes |
| Named parts | `(?P<key>\w+)=(?P<val>\w+)` | Names appear in the match list |

For the key and value pattern, a replacement of `\g<val>=\g<key>` swaps the two sides in the preview.

## What kind of regex is this?

Python's own `re` module, exactly as your scripts would run it. If your pattern works here it works in your Python code. If it comes from JavaScript, PCRE or Go it may behave differently: Python has no `\K`, variable-width look-behinds are refused, and named groups are written `(?P<name>...)`.

## Limits worth knowing

- A pattern with catastrophic backtracking, for example `(a+)+$` against a long string of a's, can freeze the window until Python finishes. rexly has no timeout, because it runs in the same thread as the interface.
- Offsets count characters, not bytes. Emoji and combining marks may look odd when highlighted since Tk counts code points.
- Overlapping group highlights are painted in group order, so an outer group hidden under an inner one is visible in the list but not in the text.
- No find-all-and-replace on files, and no multi-line pattern editor.
- The match list shows about six rows at a time, so scroll it when a pattern matches often.

## Questions

**Can it test patterns in other languages?** No, only Python.

**Why does my multi-line pattern match nothing?** Check Multiline for `^` and `$`, and Dot matches newline for `.` to cross line breaks.

**Where did my sample text go after restart?** It is not stored, to keep the file small and private.

## Maybe later

- Quick-reference panel for syntax
- Match timing and a safety timeout
- Export of the pattern as a Python snippet

## Licence

MIT; the licence file is distributed separately.
