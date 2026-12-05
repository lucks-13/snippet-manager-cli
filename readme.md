# Snippet Manager CLI

Hello everyone! this is my simple cli project for anyone who wants quick copy paste snippets withot opening a heavy app.

this project sits on the terminal so that developer with easily use it without switching to other application. the main goal of this project is to quickly store and access code as its stores them in a file which can be transfered to other system so you can continue working on your project.

# What my project does

A portable cli tool which saves text snippets with tags and timestamps in snippets.json also copies snippets straight to the clipboard when retrived, lets you search, edit and filter by tag you can also exports / imports backups.

# How to run this project

```
git clone https://github.com/lucks-13/snippet-manager-cli.git
cd snippet-manager-cli
```
```
python snip.py help
```

# Availabe comments
1. Open the interactive Menu
```
snip menu
```
2. Save a snippet
```
snip save greeting "Hello there!"
snip save git_undo "git reset --soft HEAD~1" --tag git
snip save standup
```
if you omit the snippet text [ as in `snip save standup` ] snip prompts you interactively for the text.

if a snippet with that name already exists it as (y/n) before overwriting.

3. get a snippet ( prints and copies to clipboard )
```
snip get greeting
```
4. edit a snippet
```
snip edit greeting "Hi there!"
snip edit greeting --tag personal
snip edit greeting
```
5. Rename a snippet
```
snip rename git_undo git_undo_soft
```
6. list saved snippets ( all or by tag )
```
snip list
snip list --tag git
```
7. search snippets
```
snip search reset
```
8. export and import backups
```
snip export backup.json
snip import backup.json
```
9. Delete a snippet
```
snip delete greeting
```
10. show help
```
snip help
```

# What i have learned

* handling missing or broken files safely.
* copying text straight to the clipboard using windows built in clipboard command.

# Ai Disclosure

I used chatgpt as my learning assistant to understand concept, improve my code and logical thinking and to troubleshoot errors, ai guided me to build this project and explicitly told to help me only when i got stuck. 95 to 99 % of the code is Human coding. the ai just gave me instruction when i got struck.