# Safarà Cocktail Bar — sito web

Nuova versione statica di [safarapavia.com](https://www.safarapavia.com/): una sola pagina in HTML, CSS e JavaScript, senza WordPress, database, plugin o passaggi di compilazione.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `index.html` | Tutta la pagina: testi, menu, orari, contatti |
| `css/style.css` | Stile (colori e font sono variabili in cima al file) |
| `js/main.js` | Stato aperto/chiuso, schede del menu, prenotazione WhatsApp, Instagram, mappa |
| `assets/img/`, `assets/fonts/` | Immagini ottimizzate (WebP) e font ospitati in locale |
| `Menu_Safara.pdf`, `Elenco_aiuti_ricevuti_Le_Iene.pdf` | Stessi indirizzi del vecchio sito, così link e QR code esistenti continuano a funzionare |
| `wpsafara/` | Reindirizzamenti dai vecchi indirizzi WordPress |

## Modifiche frequenti

- **Menu e prezzi**: in `index.html`, dentro `<div class="panels">`. Ogni voce è un `<li><h4>Nome</h4><p>ingredienti</p></li>`. Ricordati di sostituire anche `Menu_Safara.pdf` mantenendo lo stesso nome.
- **Orari**: vanno aggiornati in tre punti — la tabella `#hours` e il blocco `openingHoursSpecification` in `index.html`, e l’elenco `HOURS` in cima a `js/main.js` (da cui dipende l’indicatore «Aperto ora»).
- **Numero WhatsApp, profilo Instagram, indirizzo della mappa**: costanti in cima a `js/main.js`; i link nei testi sono in `index.html`.

## Social

- Anteprima del link (Open Graph) per WhatsApp, Facebook, Instagram e Telegram: immagine `assets/img/og.jpg`.
- Dati strutturati `BarOrPub` per Google (indirizzo, orari, menu, profili social).
- Prenotazione: il modulo compone un messaggio e apre WhatsApp, senza inviare dati ad alcun server.
- Ultimi post Instagram e mappa Google vengono caricati solo dopo il clic del visitatore: prima di allora il sito non contatta servizi esterni e non imposta cookie, quindi non serve un banner cookie.

## Anteprima in locale

```sh
python3 -m http.server 8000
```

poi apri <http://localhost:8000/>.

## Pubblicazione

Sono file statici: basta copiarli così come sono nella cartella principale del dominio, su qualunque hosting (anche quello attuale, via FTP) oppure su GitHub Pages, Netlify o Cloudflare Pages. Il file `.nojekyll` serve a GitHub Pages.
