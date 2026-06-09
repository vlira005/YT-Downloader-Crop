# ▶ YT Downloader

Aplicação desktop simples para baixar vídeos e áudios do YouTube, com suporte a MP4 e MP3, corte de trechos e interface gráfica.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![yt-dlp](https://img.shields.io/badge/yt--dlp-latest-red)
![FFmpeg](https://img.shields.io/badge/FFmpeg-required-green?logo=ffmpeg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)

---

## Funcionalidades

- Download de vídeos em MP4 (até 4K)
- Download de áudio em MP3
- Corte de trechos específicos por tempo (HH:MM:SS)
- Barra de progresso com velocidade e ETA em tempo real
- Interface gráfica escura e minimalista
- Arquivos salvos automaticamente na pasta Downloads

---

## Pré-requisitos

### 1. Python 3.10+
Baixe em: https://www.python.org/downloads/

### 2. Bibliotecas Python
```bash
python -m pip install yt-dlp
```

### 3. FFmpeg
Baixe em: https://github.com/BtbN/FFmpeg-Builds/releases

Baixe o arquivo `ffmpeg-master-latest-win64-gpl.zip`, extraia e mova para `C:\ffmpeg`.

Adicione `C:\ffmpeg\bin` ao PATH do Windows:
1. Pesquise **"Variáveis de ambiente"** no menu Iniciar
2. Edite a variável **Path** em "Variáveis do sistema"
3. Adicione `C:\ffmpeg\bin` e clique OK

Verifique a instalação:
```bash
ffmpeg -version
```

---

## Como usar

### Rodando pelo Python
```bash
python downloader.py
```

### Rodando como aplicativo (sem terminal)
Renomeie o arquivo para `downloader.pyw` e dê dois cliques para abrir.

### Gerando um executável `.exe`
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "YT Downloader" downloader.py
```
O executável ficará em `dist/YT Downloader.exe`.

---

## Como funciona

1. Cole a URL do vídeo do YouTube no campo indicado
2. Escolha o formato: **MP4** (vídeo) ou **MP3** (áudio)
3. Opcionalmente, ative o **Corte** e defina o trecho desejado (Início e Fim)
4. Clique em **Baixar**

O arquivo será salvo na pasta **Downloads** do usuário.

---

## Estrutura do projeto

```
yt-downloader/
├── downloader.py   # Código principal
└── README.md       # Este arquivo
```

---

## Dependências

| Dependência | Versão | Descrição |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | latest | Download de vídeos |
| [FFmpeg](https://ffmpeg.org/) | any | Conversão e merge de áudio/vídeo |
| tkinter | built-in | Interface gráfica |

---

## Observações

- O FFmpeg **não** é incluído no `.exe` gerado pelo PyInstaller — ele deve estar instalado separadamente na máquina que for rodar o programa.
- Antivírus podem sinalizar o `.exe` como falso positivo — basta liberar nas configurações do Windows Defender.
- A primeira abertura do `.exe` pode ser um pouco mais lenta (comportamento normal do PyInstaller).

---

## Licença

Este projeto é de uso pessoal e livre. Sinta-se à vontade para modificar e distribuir.
