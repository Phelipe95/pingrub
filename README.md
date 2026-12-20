<div align="center">

# 🐧 PinGRUB

**Um tema de GRUB com um pinguim que claramente não pula o treino.**

![Prévia do menu PinGRUB](docs/previa-1080p.png)

![GRUB 2](https://img.shields.io/badge/GRUB-2-d86418?style=for-the-badge)
![Ubuntu](https://img.shields.io/badge/Ubuntu-26.04-14100d?style=for-the-badge&logo=ubuntu&logoColor=white)
![Secure Boot](https://img.shields.io/badge/Secure_Boot-compatível-d86418?style=for-the-badge)
![Resolução](https://img.shields.io/badge/1080p_e_4K-14100d?style=for-the-badge)

### [📖 Passo a passo de instalação](INSTALACAO.md)

</div>

---

## ⚡ Instalação rápida

```bash
git clone https://github.com/Phelipe95/pingrub.git
cd pingrub
sudo ./instalar.sh
```

Reinicie e pronto. Primeira vez, ou usa Windows com BitLocker? Siga o [passo a passo](INSTALACAO.md).

---

## 🎨 Detalhes

| Seletor | Menu |
|:---:|:---:|
| <img src="docs/pegada.png" width="330" alt="Pegada preta com relevo de terra"> | <img src="docs/menu.png" width="400" alt="Itens do menu com a pegada ao lado"> |
| Uma pegada preta, como se ele tivesse pisado na terra | Texto nítido e linha de contagem regressiva |

| Luz e sombra | Pés |
|:---:|:---:|
| <img src="docs/luz.png" width="365" alt="Tronco do pinguim com luz e sombra"> | <img src="docs/pes.png" width="365" alt="Pés laranja com garras"> |
| Brilho nos músculos e contorno iluminado | Laranja, com garras e sombra riscada no chão |

---

## ✨ O que ele faz

- **Alta definição:** 1920×1080 por padrão e 3840×2160 com `--4k`.
- **Funciona com Secure Boot:** não é preciso desligar nada na BIOS.
- **Menu sempre atualizado:** kernels novos entram sozinhos a cada `update-grub`.
- **Não altera o `/etc/default/grub`:** as opções ficam em um arquivo próprio.
- **Se a instalação falhar, volta atrás:** o menu anterior é restaurado.

## 🔐 Por que os textos são imagens?

Com o Secure Boot ligado, o GRUB recusa fontes externas e só oferece a dele, de 16 pixels, minúscula numa tela Full HD.

O PinGRUB contorna isso: no fim de cada `update-grub`, o script `99_pingrub` desenha o nome de cada item como imagem e a liga ao menu. Se ele falhar, o menu continua funcionando com a fonte básica.

## ⚙️ Personalizar

Edite `/etc/default/grub.d/pingrub.cfg` e depois rode `sudo update-grub`:

| Opção | Padrão | O que muda |
|---|---|---|
| `GRUB_TIMEOUT` | `10` | Segundos até iniciar sozinho (`-1` espera para sempre) |
| `GRUB_GFXMODE` | `1920x1080,auto` | Resolução do menu |
| `GRUB_DISABLE_OS_PROBER` | `false` | `true` deixa de procurar o Windows e outros sistemas |

> Reinstalar o tema recria esse arquivo com os valores padrão.

## 📁 Estrutura

```text
pingrub/
├── README.md            você está aqui
├── INSTALACAO.md        passo a passo
├── LICENCA-FONTE-UBUNTU.txt
├── instalar.sh          instala o tema
├── desinstalar.sh       volta ao menu padrão
├── docs/                imagens desta página
├── tema/
│   ├── pingrub-1080p/   tema pronto em Full HD
│   └── pingrub-4k/      tema pronto em 4K
└── src/
    ├── 99_pingrub       desenha os nomes do menu
    ├── arte.py          monta o pinguim
    ├── pegada.py        gera a pegada
    ├── tema.py          monta as pastas do tema
    ├── common.py        funções usadas pelos outros scripts
    └── ref-*.png        desenhos originais
```

<details>
<summary><b>🛠️ Gerar a arte de novo</b> (só se quiser mudar o desenho)</summary>

<br>

```bash
python3 -m venv ~/.cache/pingrub/venv
~/.cache/pingrub/venv/bin/pip install numpy scipy pillow opencv-python-headless
mkdir -p ~/.cache/pingrub/w

cd src
~/.cache/pingrub/venv/bin/python arte.py
~/.cache/pingrub/venv/bin/python pegada.py
~/.cache/pingrub/venv/bin/python tema.py
```

Depois, rode `sudo ./instalar.sh` de novo.

</details>

## 📄 Fonte

Os textos usam a Ubuntu Sans, distribuída sob a [Ubuntu Font Licence](LICENCA-FONTE-UBUNTU.txt).

---

<div align="center">

**🐾 Bom boot.**

</div>
