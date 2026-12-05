# BioShock Port — Source Code do Patch PT-BR

Este diretório contém o patcher universal usado para atualizar APKs do BioShock Port sem modificar o código nativo do jogo. Ele trabalha diretamente nos arquivos DEX, no AndroidManifest.xml e na tabela de recursos do APK.

## O que este source faz

O patcher localiza textos da interface do launcher/port e aplica português brasileiro quando o idioma do Android começa com `pt`. Para outros idiomas, o texto original em inglês é mantido. O escopo inclui `LauncherActivity`, `BioShockActivity`, `QuickMenu`, telas de salvamentos, gráficos, Texturas HD, controles, HUD, cheats e reinicialização.

Os métodos, tipos, nomes de arquivos, chaves de configuração, comandos do console, bibliotecas `lib/*.so`, package name, versionCode, minSdk, targetSdk e ABI são preservados. A assinatura é aplicada novamente com a chave fixa do projeto.

## Correção adicional v0.8.1

O arquivo `data/translations_ptbr_fix_v0_8_1.json` foi adicionado depois de uma auditoria específica da interface da v0.8.1. Ele cobre variantes que não estavam no glossário anterior, como `Start`, `START`, `STARTING`, `play`, `RESTART`, `Default`, `Loaded`, `HUD layout`, `Sharper HUD: sharpness` e `← BACK`.

O patcher possui filtros de segurança. Por isso, tokens como `start`, `play`, `Native`, `AutoSave` e `Deleted` podem ser recusados quando também são usados como identificadores, chaves, nomes de arquivo ou comandos internos. Isso é intencional e evita quebrar o aplicativo. As frases visíveis do botão, como `Start the game`, são tratadas pelo glossário principal.

## Como aplicar em uma nova atualização

Instale Python 3.8 ou superior e a dependência `cryptography`:

```bash
python3 -m pip install -r requirements.txt
```

Coloque o APK original novo em uma pasta de entrada e execute:

```bash
python3 patch_apk.py inspect caminho/NOVO.apk
python3 patch_apk.py untranslated caminho/NOVO.apk --out untranslated.json
python3 patch_apk.py patch caminho/NOVO.apk --outdir out
python3 tests/selftest.py caminho/NOVO.apk
```

Para duas arquiteturas:

```bash
python3 patch_apk.py patch \
  caminho/BioShock-64bit.apk \
  caminho/BioShock-32bit.apk \
  --outdir out
```

O arquivo `data/config.json` já inclui todos os glossários, inclusive a correção da v0.8.1. Para uma atualização futura, não remova os arquivos anteriores. Adicione um novo JSON de correções e inclua-o no fim de `translation_files`.

## Assinatura e atualização por cima

Para o Android aceitar uma atualização por cima, o APK novo precisa usar exatamente a mesma chave privada e o mesmo certificado. Os APKs deste pacote usam o certificado SHA-256:

```text
aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50
```

Nunca execute `init-key` em uma cópia que já contém a chave do projeto. Isso criaria uma chave diferente e impediria a atualização por cima. Faça backup dos arquivos em `signing/` e mantenha a chave privada fora de repositórios públicos. Se a chave privada for perdida, não será possível manter a atualização direta; será necessário desinstalar a versão anterior.

## Verificações obrigatórias

Antes de distribuir uma nova build, execute:

```bash
python3 patch_apk.py check-sig out/ARQUIVO-PT-BR.apk
python3 tests/selftest.py caminho/ORIGINAL.apk
```

O teste confirma ZIP íntegro, assinatura v2, alinhamento das entradas, preservação das bibliotecas nativas, equivalência de métodos e tipos, preservação das strings usadas pela lógica e manutenção do package name/versionName.

## Limitações

A validação é estática e não substitui teste em aparelho Android. Faça backup dos salvamentos antes de trocar a instalação. Relatórios de crash, categorias técnicas, nomes de dispositivos, comandos de cheat, teclas e outros identificadores podem continuar em inglês de propósito.
