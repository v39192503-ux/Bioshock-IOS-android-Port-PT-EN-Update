# Prompt operacional para outra IA — atualização BioShock Port PT-BR

Você recebeu um source específico do BioShock Port. Sua tarefa é atualizar os APKs originais fornecidos pelo usuário, traduzindo o launcher/port para PT-BR e preservando a assinatura do projeto.

## Antes de editar

Leia `SOURCE_README_PT-BR.md`, `FUTURE_UPDATE_GUIDE_PT-BR.md`, `AI_INSTRUCTIONS.md` e `README.md`. Instale `requirements.txt`. Nunca altere o APK original.

Execute `tools/prepare_future_update.py` em todos os APKs e leia os inventários antes de aplicar qualquer alteração. Não presuma ABI, versão, package ou compatibilidade pelo nome do arquivo.

## Regras obrigatórias

- Use a chave existente em `signing/signing_key.pem`; não gere outra.
- Preserve package name, versionCode, versionName original além do rótulo documentado, minSdk, targetSdk, ABI e `lib/*.so`.
- Traduza somente strings visíveis do launcher/port.
- Não traduza chaves de configuração, comandos, cheats, nomes de arquivos, diretórios, intents, permissões, extensões, formatos, nomes de dispositivos ou textos de diagnóstico.
- Não force strings rejeitadas pela análise de segurança.
- Preserve placeholders, escapes, espaços, pontuação e fragmentos concatenados.
- Não use apktool, recompilação do projeto ou edição manual de smali sem documentar uma incompatibilidade real do patcher.

## Fluxo de execução

```bash
python3 -m pip install -r requirements.txt
python3 tools/prepare_future_update.py input/*.apk --outdir audit
python3 patch_apk.py inspect input/NOVO.apk
python3 patch_apk.py untranslated input/NOVO.apk --out audit/NOVO.untranslated.json
```

Classifique os candidatos. Crie um novo arquivo como `data/translations_ptbr_vX_Y_Z.json` somente para textos visíveis confirmados. Inclua-o no final de `data/config.json`. Em seguida execute:

```bash
python3 patch_apk.py patch input/*.apk --outdir output
python3 tests/selftest.py input/NOVO-64bit.apk
python3 tests/selftest.py input/NOVO-32bit.apk
python3 patch_apk.py check-sig output/NOVO-64bit-PT-BR.apk
python3 patch_apk.py check-sig output/NOVO-32bit-PT-BR.apk
```

Todas as linhas do `selftest.py` precisam mostrar `PASS`. Leia cada relatório JSON e explique qualquer item pulado no changelog.

## Falhas que exigem parada

Pare e informe a incompatibilidade se ocorrer qualquer uma destas situações:

- DEX com versão/seção não suportada.
- Falha em `verify_dex`.
- Métodos ou tipos diferentes dos originais.
- Biblioteca nativa alterada.
- Assinatura diferente da chave do projeto.
- APK final maior que o original quando a operação exigir tamanho compatível.
- Texto visual novo não distinguível de uma chave usada pela lógica.

Não remova conteúdo do APK e não use `allow_translate` sem evidência no bytecode e teste de regressão.

## Resultado final

Entregue os APKs separados por ABI, os inventários, relatórios, JSON de traduções, changelog, hashes e o source público. Nunca coloque `signing_key.pem` em um repositório público. Informe claramente se houve apenas validação estática ou teste real em aparelho.


## Baseline version pinned: BioShock launcher 0.9.34

The published PT-BR patch is specifically based on the original upstream launcher 0.9.34 (package com.bioshockport.cloud). Exact source APK SHA-256 values and ABIs are recorded in data/launcher_version.json. The version-specific glossary is data/translations_ptbr_v0_9_34.json (118 entries); with cumulative glossaries, the patcher applied 710 translations to each APK.

Before patching, audit the original APKs and validate the baseline:

    python tools/prepare_future_update.py input/*.apk --outdir audit
    python tools/validate_launcher_target.py audit/*.inventory.json

The validator deliberately fails if launcher version, package, ABI, or source APK hash differs. Do not bypass it for a new upstream release. For a future launcher version, inspect the new APKs, create translations_ptbr_vX_Y_Z.json, update data/config.json, then update data/launcher_version.json with the new version, source APK names, SHA-256 values, and ABIs. Add reviewed translations only; preserve older versioned dictionaries. Run all self-tests and verify both APKs before publishing.
