# AasList

AasList — simple, compact crunch-like wordlist generator (educational / ethical use only).

## ✨ Features
- Custom charset mode (`--charset`)
- Mask mode with tokens: `?l ?u ?d ?s ?c`
- Min/max length, limit, chunked streaming
- Write to stdout or file

## 💻 Usage Examples
- Charset:  
  `./AasList.py -c abc --min 1 --max 4 --limit 50`

- Mask:  
  `./AasList.py -m '?l?l?d?d' --limit 100`

- Custom Charset:  
  `./AasList.py -m '?c?c?d' --custom 'abc!' -o out.txt`

## ⚠️ Safety
Only use on systems you **own** or have **explicit permission** to test.  
Misuse is illegal.

## 🪪 License
MIT License © 2025 M. Aasath
