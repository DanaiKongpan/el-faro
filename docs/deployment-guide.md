# El Faro — Guía de despliegue de un nodo nuevo
## De laptop reciclada a nodo El Faro completo

**Versión:** diciembre 2026 · basada en la bitácora de node #2 (Capítulos 1–12)
**Para:** configurar el pendrive de instalación y preparar las laptops nuevas del capstone.

> Esta guía condensa todo lo aprendido en node #2. Cada "⚠️ FALLO" marca un problema
> que ya nos pasó y nos costó horas — sigue el paso tal cual y lo evitas.

---

## Parte 0 — Qué contiene este kit

```
elfaro_kit/
├── GUIA_DESPLIEGUE.md          ← este documento
├── stack/                       ← todo lo que se copia a /home/el-faro/elfaro/
│   ├── main.py                  ← backend FastAPI (whisper.cpp + elfaro3-mini + HTTPS)
│   ├── index.html               ← frontend
│   ├── serve_https.py           ← servidor HTTPS del frontend (:5500)
│   ├── Modelfile                ← modelo base elfaro3
│   ├── Modelfile.mini           ← elfaro3-mini (EL MODELO DE DESPLIEGUE, 9s)
│   ├── requirements.txt         ← dependencias Python del backend
│   ├── mesh-up.sh               ← levanta el mesh (autodetecta el dongle)
│   ├── ap-up.sh                 ← levanta el hotspot "ElFaro" (autodetecta el dongle)
│   ├── hostapd-elfaro.conf      ← config del AP
│   ├── dnsmasq-elfaro.conf      ← config DHCP del AP
│   └── gen-cert.sh              ← genera el certificado HTTPS
└── systemd/                     ← servicios de arranque automático
    ├── elfaro-ollama.service
    ├── elfaro-backend.service
    ├── elfaro-frontend.service
    └── elfaro-ap.service
```

**Importante:** este kit trae los **scripts y configuraciones**, no los binarios ni los
modelos (Ollama, Moondream, whisper.cpp). Esos se descargan de internet (pasos abajo).
Para un despliegue 100% offline en campo, archiva también los binarios descargados en
el propio pendrive — ver "Parte 7".

---

## Parte 1 — Grabar el pendrive de instalación (Xubuntu)

### 1.1 Descargar la ISO correcta

Descarga **`xubuntu-24.04.4-desktop-amd64.iso`** (~4 GB) desde la sección
**"Direct Downloads"** de xubuntu.org (mirror alemán: ftp.tu-chemnitz.de).

> ⚠️ **FALLO #1 — archivo equivocado.** La página prioriza los torrents. Si descargas
> el `.iso.torrent` pesa ~386 KB, no 4 GB. **Verifica el tamaño: debe ser GB, no KB.**

### 1.2 Grabar con Rufus

| Parámetro | Valor | Por qué |
|---|---|---|
| Device | tu pendrive | — |
| Partition scheme | **MBR** | las laptops viejas (E6420) son BIOS legacy |
| Target system | **BIOS (or UEFI-CSM)** | idem |
| File system | FAT32 | por defecto |

Si Rufus avisa de versiones de GRUB distintas → **Yes** (descarga unos KB).

### 1.3 Grabar en DD Image mode

Cuando Rufus pregunte el modo, elige **DD Image mode**, no ISO Image mode.

> ⚠️ **FALLO #2 — arranque colgado en GRUB.** En ISO mode, el E6420 se quedó en
> `Welcome to GRUB!` con un guión parpadeante, sin avanzar. En hardware con BIOS legacy
> y GPU discreta de época, **DD mode es la opción por defecto, no el plan B.**
>
> Efecto normal: tras grabar en DD mode, Windows dirá que las unidades D:/E: "no son
> accesibles". No es un error — DD escribe particiones que Windows no sabe leer.

> **Nota para laptops más modernas:** si una laptop nueva es UEFI (no legacy), usa
> partition scheme **GPT** y target **UEFI (non-CSM)**. Comprueba el modo en la BIOS
> (tecla F2 o F12 al encender) antes de grabar.

---

## Parte 2 — Instalar Xubuntu

Arranca desde el USB (pulsa **F12** repetidamente desde el instante de encendido).

> ⚠️ El timing es la causa de fallo más común, no la tecla. Pulsa ~1 vez por segundo
> desde que enciendes. Si ves el logo del sistema, ya es tarde — reinicia y repite.

Opciones de instalación:

| Opción | Selección |
|---|---|
| Tipo | Interactive |
| Aplicaciones | **Xubuntu Minimal** (sin ofimática; recursos para inferencia) |
| Conexión a red | Sí (descarga drivers) |
| Software de terceros | **Sí** (drivers propietarios) |
| Particionado | **Erase disk and install** (borra el Windows bloqueado) |

Configuración recomendada: hostname `node3` (o el que toque), usuario **`el-faro`**.

> **Usa siempre el usuario `el-faro`** — los servicios systemd y las rutas del kit
> asumen ese nombre. Si usas otro, hay que editar las rutas en los `.service`.

La fase "Setting up the system" muestra un punto que oscila (no una barra %). Es normal;
en HDD de 2011 es lenta. No está colgada.

---

## Parte 3 — Instalar la capa de inteligencia (Ollama + modelos)

### 3.1 Actualizar repos primero

```bash
sudo apt update
```

> ⚠️ **FALLO (ffmpeg/paquetes 404).** Las listas de paquetes vienen desactualizadas de
> fábrica. `apt update` ANTES de cualquier `apt install` evita errores 404. Regla del
> proyecto: *las dependencias remotas de un sistema offline caducan.*

### 3.2 Instalar Ollama (formato .tar.zst)

```bash
sudo apt install -y zstd curl

curl -L https://github.com/ollama/ollama/releases/latest/download/ollama-linux-amd64.tar.zst \
     -o ollama.tar.zst

ls -lh ollama.tar.zst          # debe pesar ~1.3 GB — si pesa 9 bytes, la URL cambió
sudo tar --zstd -C /usr/local -xf ollama.tar.zst
/usr/local/bin/ollama --version
```

> ⚠️ **FALLO #3 — instalador que miente.** `curl ... install.sh | sh` reportó éxito
> sin instalar nada. **Verifica siempre a mano:** `ollama --version` debe responder.
>
> ⚠️ **FALLO #4 — URLs caducadas.** Ollama pasó de `.tgz` a **`.tar.zst`**. Las guías
> viejas con `.tgz` devuelven un archivo de 9 bytes que dice "Not Found". Usa `.tar.zst`.
>
> ⚠️ **FALLO #5 — comandos pegados.** Ejecuta **un comando por línea**. Pegar dos juntos
> hizo que `tar` imprimiera su versión en vez de extraer.

### 3.3 Arreglar el PATH

```bash
echo 'export PATH=$PATH:/usr/local/bin' >> ~/.bashrc
source ~/.bashrc
```

> ⚠️ **FALLO #9 — `.bashrc` corrupto.** Escribe esa línea EXACTA. Una línea malformada
> con dos comandos concatenados (`export PATH=... source ~/.bashrc`) rompió cada terminal
> con `not a valid identifier` y abortaba los scripts. Un `.bashrc` que hace `source` de
> sí mismo es un bucle — evítalo.

### 3.4 Descargar el modelo y crear elfaro3-mini

```bash
OLLAMA_HOST=0.0.0.0:11434 ollama serve &     # dejar corriendo
ollama pull moondream

# crear el modelo de despliegue (copia Modelfile.mini del kit a esta carpeta primero)
ollama create elfaro3-mini -f Modelfile.mini
ollama create elfaro3 -f Modelfile           # opcional: variante base

# prueba rápida
ollama run elfaro3-mini "what is a lighthouse?"
```

elfaro3-mini responde en **~9 s en caliente** (~2.2 GB RAM). Es el modelo por defecto.

---

## Parte 4 — Instalar la voz (whisper.cpp)

```bash
sudo apt install -y git build-essential ffmpeg

cd /home/el-faro
git clone https://github.com/ggerganov/whisper.cpp
cd whisper.cpp
cmake -B build && cmake --build build --config Release
bash ./models/download-ggml-model.sh base
```

Esto deja el binario en `/home/el-faro/whisper.cpp/build/bin/whisper-cli` y el modelo en
`/home/el-faro/whisper.cpp/models/ggml-base.bin` — exactamente las rutas que espera
`main.py`.

> Hallazgo del proyecto: en e-waste, "escuchar es caro, hablar es barato". whisper base
> ≈ 30 s/100% precisión; tiny ≈ 13 s/~80%. Usa base por defecto; baja a tiny si una
> laptop es muy lenta (cambia `ggml-base.bin` → `ggml-tiny.bin` en main.py).

---

## Parte 5 — Instalar el stack (backend + frontend)

### 5.1 Copiar los archivos del kit

Copia **todo el contenido de `stack/`** a `/home/el-faro/elfaro/`:

```bash
mkdir -p /home/el-faro/elfaro
# (copia aquí main.py, index.html, serve_https.py, Modelfile*, requirements.txt,
#  mesh-up.sh, ap-up.sh, *.conf, gen-cert.sh  desde el pendrive)
cd /home/el-faro/elfaro
chmod +x *.sh
```

### 5.2 Entorno Python

```bash
sudo apt install -y python3-venv
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
```

### 5.3 Generar el certificado HTTPS

```bash
./gen-cert.sh        # crea cert.pem y key.pem
```

> ⚠️ **FALLO #10 — mic bloqueado sin HTTPS.** Los navegadores móviles bloquean el
> micrófono en orígenes no seguros. Por eso backend y frontend van por HTTPS con este
> certificado autofirmado.

### 5.4 Prueba manual (antes de automatizar)

```bash
# terminal 1 — backend
cd /home/el-faro/elfaro && ./venv/bin/python3 main.py
# terminal 2 — frontend
cd /home/el-faro/elfaro && python3 serve_https.py
```

Abre `https://localhost:5500` en la laptop. Si funciona, pasa a la persistencia.

> ⚠️ **FALLO (puerto ocupado).** Si el backend dice "address already in use", mata el
> proceso viejo: `pkill -f "python3 main.py"`.

---

## Parte 6 — Hotspot y acceso desde el teléfono

### 6.1 Instalar y levantar el AP

```bash
sudo apt install -y hostapd dnsmasq batctl iw
sudo ./ap-up.sh
```

El script autodetecta el dongle AR9271, emite la red **`ElFaro`** (pass `faro1234`) y
reparte IPs por DHCP.

> ⚠️ **FALLO #7 — conflicto puerto 53.** dnsmasq chocaba con systemd-resolved. Resuelto
> en `dnsmasq-elfaro.conf` con `port=0` (solo DHCP, sin DNS). Ya está arreglado en el kit.
>
> ⚠️ **FALLO #8 — línea `bash` espuria.** Un script que "termina sin hacer nada" suele
> tener basura en la primera línea. Diagnostica con `bash -x ap-up.sh`.

### 6.2 Desde el teléfono

1. Conéctate a la WiFi **`ElFaro`** (contraseña `faro1234`).
2. Abre **`https://192.168.50.1:5500`** en el navegador.
3. **Acepta el aviso de certificado en `:5500` Y TAMBIÉN en `:8000`** (son dos
   aprobaciones separadas).

> ⚠️ **FALLO #10 bis — aprobar solo un puerto.** Si apruebas el certificado solo en uno,
> la interfaz dirá "API offline". Hay que aprobar ambos.
>
> ⚠️ **FALLO #11 — caché del móvil.** Si ves una versión vieja, abre en **incógnito**
> (ignora la caché). El frontend ya autodetecta el host, así que funciona igual por
> localhost, por el AP y por el mesh.

---

## Parte 7 — Persistencia (arranque automático)

### 7.1 Instalar los servicios

Copia los cuatro `.service` de `systemd/` a `/etc/systemd/system/` y:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now elfaro-ollama.service
sudo systemctl enable --now elfaro-backend.service
sudo systemctl enable --now elfaro-frontend.service
sudo systemctl enable --now elfaro-ap.service
```

> ⚠️ Tras editar cualquier `.service`: `sudo systemctl daemon-reload` (si no, avisa
> "unit file changed on disk").

### 7.2 Autonomía física (para el rack cerrado)

```bash
# que no se suspenda al cerrar la tapa
sudo sed -i 's/^#*HandleLidSwitch=.*/HandleLidSwitch=ignore/' /etc/systemd/logind.conf
sudo systemctl restart systemd-logind
```

En la **BIOS**: activa **Wake on AC** (Power Management) → la laptop enciende sola al
conectar corriente.

> ⚠️ **LÍMITE TÉRMICO (Cap. 12).** Cerrada y bajo carga sostenida, la CPU llega a
> **87–91 °C**. El enclosure del rack **no puede ser hermético** — necesita ventilación
> alineada al flujo del ventilador. La arcilla estabiliza, no evacúa el calor sola.
>
> ⚠️ **GUI congelada al reabrir la tapa.** El sistema sigue respondiendo por red, pero
> la pantalla se congela. El nodo es **headless de facto** → configura SSH para
> administrarlo sin abrir la tapa: `sudo apt install -y openssh-server`.

---

## Parte 8 — Levantar el mesh entre nodos (opcional)

En cada nodo, con el dongle AR9271 puesto:

```bash
# node con IP .2
sudo ./mesh-up.sh 192.168.199.2/24
# otro nodo con IP .1
sudo ./mesh-up.sh 192.168.199.1/24
```

Prueba desde un nodo hacia el otro, sin internet:

```bash
sudo batctl n                      # debe listar al vecino (espera 15-20 s)
ping -c 4 192.168.199.2
curl http://192.168.199.2:11434/api/generate \
  -d '{"model":"elfaro3-mini","prompt":"what is a lighthouse?","stream":false}'
```

> El dongle AR9271 (`0cf3:9271`, driver `ath9k_htc`) es **estructural**: las tarjetas
> WiFi internas de 2011 hacen IBSS pero no AP, y las de ~2022 hacen AP pero no IBSS.
> Verifica con `lsusb | grep -i atheros` (quieres `0cf3:9271`).

---

## Checklist rápido por laptop nueva

- [ ] USB grabado (ISO verificada en GB, DD mode)
- [ ] Xubuntu instalado, usuario `el-faro`, `sudo apt update`
- [ ] Ollama instalado (`.tar.zst`), PATH arreglado, `ollama --version` responde
- [ ] `elfaro3-mini` creado y probado (~9 s)
- [ ] whisper.cpp compilado en las rutas que espera main.py
- [ ] stack copiado a `/home/el-faro/elfaro/`, venv + requirements
- [ ] certificado generado (`gen-cert.sh`)
- [ ] prueba manual OK en `https://localhost:5500`
- [ ] AP `ElFaro` levanta, teléfono accede (ambos certificados aprobados)
- [ ] servicios systemd habilitados, reinicio de prueba OK
- [ ] tapa cerrada + Wake on AC configurados; SSH instalado
- [ ] (opcional) mesh probado contra otro nodo

---

*Para el despliegue 100% offline: archiva en el propio pendrive `ollama.tar.zst`, el
modelo moondream (export desde `~/.ollama/models`), y la carpeta `whisper.cpp` ya
compilada, con sus checksums. Un nodo en campo no puede resolver una URL rota.*
