<div align="center">

# 🐾 Instalando o PinGRUB

**Cinco passos, sem desligar o Secure Boot.**

![Menu](docs/menu.png)

`1 Conferir` → `2 Instalar` → `3 Verificar` → `4 Reiniciar` → `5 Windows`

[← Voltar ao README](README.md)

</div>

---

## 1️⃣ Conferir

Você precisa de:

- [ ] Ubuntu com GRUB 2
- [ ] Sua senha de administrador
- [ ] **Se usa Windows com BitLocker:** a chave de recuperação guardada no celular

> [!WARNING]
> Abrir o Windows pelo GRUB pode fazer o BitLocker pedir a chave de recuperação. Nada é apagado, mas sem a chave você não entra no Windows. Ela também fica na conta Microsoft, se foi salva lá: <https://aka.ms/myrecoverykey>

---

## 2️⃣ Instalar

Abra o terminal na pasta do projeto e rode **um** dos comandos:

| Sua tela | Comando |
|---|---|
| Full HD (1920×1080) | `sudo ./instalar.sh` |
| 4K (3840×2160) | `sudo ./instalar.sh --4k` |

<details>
<summary>O que o instalador faz?</summary>

<br>

1. Guarda uma cópia do menu original em `/var/backups/pingrub/`
2. Copia o tema para `/boot/grub/themes/pingrub/`
3. Cria `/etc/default/grub.d/pingrub.cfg` e `/etc/grub.d/99_pingrub`
4. Roda o `update-grub` e confere o resultado
5. Se algo falhar, restaura o menu anterior

</details>

---

## 3️⃣ Verificar

No fim, deve aparecer algo assim:

```text
PinGRUB: rotulos em alta definicao aplicados

Itens do menu:
  - Ubuntu
  - Opções avançadas para Ubuntu
  - Windows Boot Manager (em /dev/nvme0n1p1)
  - UEFI Firmware Settings
PinGRUB instalado em alta definicao (1920x1080).
```

> [!TIP]
> O que importa é a última linha. Os itens variam de um computador para outro.

---

## 4️⃣ Reiniciar

```bash
reboot
```

O pinguim aparece por 10 segundos e depois o Ubuntu inicia sozinho.

| Tecla | Ação |
|:---:|---|
| <kbd>↑</kbd> <kbd>↓</kbd> | Mover a pegada |
| <kbd>Enter</kbd> | Iniciar o item escolhido |
| <kbd>E</kbd> | Editar o item, só para esta vez |
| <kbd>C</kbd> | Abrir o console do GRUB |
| <kbd>Esc</kbd> | Voltar |

---

## 5️⃣ Windows com BitLocker

**Não usa BitLocker?** Você já terminou. 🎉

**Usa?** Escolha um caminho e fique sempre nele:

### 🅰️ Abrir o Windows pelo menu de boot do computador

É o mais simples. Ao ligar, aperte a tecla do menu de boot (<kbd>F12</kbd> nos Dell) e escolha *Windows Boot Manager*. Esse caminho não passa pelo GRUB.

### 🅱️ Abrir o Windows pelo PinGRUB

1. Entre no Windows pelo caminho 🅰️.
2. Abra o **Terminal como administrador** e suspenda a proteção por uma reinicialização:
   ```powershell
   manage-bde -protectors -disable C: -RebootCount 1
   ```
3. Reinicie e escolha **Windows Boot Manager** no PinGRUB.
4. Já no Windows, confira se a proteção voltou:
   ```powershell
   manage-bde -status C:
   ```

> [!NOTE]
> Uma atualização da BIOS ou do GRUB pode fazer o pedido da chave aparecer de novo. Mantenha a chave sempre à mão.

---

## 🩹 Se algo der errado

| O que aconteceu | Como resolver |
|---|---|
| O menu não aparece | Ligue o computador apertando <kbd>Esc</kbd> e rode `sudo ./instalar.sh` de novo |
| O Windows não está na lista | Rode `sudo os-prober` e depois `sudo update-grub` |
| O texto ficou minúsculo | Rode `sudo apt install python3-pil` e depois `sudo update-grub` |
| A imagem ficou esticada | Sua tela tem outro formato; ajuste `GRUB_GFXMODE` em `/etc/default/grub.d/pingrub.cfg` e rode `sudo update-grub` |
| O computador entra direto no Windows | Na BIOS, coloque **ubuntu** em primeiro na ordem de boot |
| O BitLocker pediu a chave | Digite a chave de recuperação e siga o **passo 5** |

---

## 🗑️ Desinstalar

```bash
sudo ./desinstalar.sh
```

Remove o tema e volta ao menu padrão do Ubuntu.

---

<div align="center">

**Tudo certo? Então o pinguim cuida do resto.** 🐧💪

[← Voltar ao README](README.md)

</div>
