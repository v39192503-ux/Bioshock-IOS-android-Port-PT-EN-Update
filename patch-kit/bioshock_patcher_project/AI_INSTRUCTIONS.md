# Instruções para outra IA — atualizar o BioShock Port para uma versão nova

Objetivo: gerar os APKs 32 e 64 bits da versão nova **com o mesmo padrão de correções** e **a mesma assinatura**.

## Regras que não podem ser quebradas
1. **Use sempre `signing/signing_key.pem` e `signing_cert.pem`.** Nunca rode `init-key --force`, nunca crie outra chave,
   nunca assine com outra ferramenta. A assinatura precisa ser idêntica à das versões anteriores
   (SHA-256 do certificado: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`).
2. **Não traduza nada que o código usa como valor**: chaves de configuração, comandos do console
   (`God`, `Fly`, `Walk`, `open `, `Slomo`...), nomes de teclas/botões, nomes de arquivos/pastas, tags XML, nomes de
   dispositivos, intents/permissões, formatos de data. Traduza só frases de interface.
3. Mantenha `%s`, `%d`, `%.1f`, `\n`, espaços no começo/fim, aspas e parênteses idênticos ao inglês.
   Muitos textos são pedaços concatenados (`"Excluir " + nome + "?"`); traduza o pedaço, não a frase inteira imaginada.
4. Não edite o código do patcher para "forçar" um texto marcado como arriscado. Se achar que um texto é seguro,
   confira o bytecode e coloque em `allow_translate` no `data/config.json`, explicando no changelog.
5. Não altere `versionName`, pacote, bibliotecas nativas (`lib/`), nem outras classes.

## Passo a passo
```bash
pip install -r requirements.txt
python3 patch_apk.py inspect NOVO-64bit.apk                  # confere labels, versão, dex
python3 patch_apk.py patch NOVO-64bit.apk NOVO-32bit.apk --outdir out
python3 patch_apk.py untranslated NOVO-64bit.apk --out novos.json
```
1. Em `novos.json`, ignore tudo com `risky` não vazio e tudo que seja identificador/comando/tecla/arquivo.
2. Traduza para PT-BR as frases de interface restantes (principalmente o menu de **Gráficos**, **Texturas HD**,
   **Controles**, **Salvamentos**) em `data/translations_ptbr_vX_Y_Z.json`, usando o vocabulário já adotado:
   Controle (não "controlador"), reinicia (para "restarts"), Taxa de quadros, Panorâmica, Salvar/Cancelar/Voltar,
   Texturas HD, Salvamentos, Backup.
3. Adicione o arquivo em `translation_files` no `data/config.json` e rode `patch` de novo.
4. Rode `python3 tests/selftest.py NOVO-64bit.apk` e `... NOVO-32bit.apk`: todas as linhas devem ser `PASS`.
5. Confira `out/reports/*.report.json` (o que foi pulado e por quê) e escreva o changelog no mesmo formato de
   `CHANGELOG-v0.7.97-PT-BR.md`.

## Se algo der erro
- `Unsupported ...`: o dex da versão nova usa algo que o patcher não conhece. Não contorne; corrija `dexio.py`
  mantendo `verify_dex` passando.
- Texto novo no launcher aparece em inglês: está em `untranslated` (falta tradução) ou foi pulado por segurança (veja o report).
- Se mudou o nome do app em outra versão: ajuste `label_replacements` no `data/config.json` (`inspect` mostra os labels atuais).
- Traduções de uma APK de referência que tenha tabela `LocaleStrings.t`: `python3 patch_apk.py extract-translations REF.apk`.


## Baseline version pinned: BioShock launcher 0.9.34

The published PT-BR patch is specifically based on the original upstream launcher 0.9.34 (package com.bioshockport.cloud). Exact source APK SHA-256 values and ABIs are recorded in data/launcher_version.json. The version-specific glossary is data/translations_ptbr_v0_9_34.json (118 entries); with cumulative glossaries, the patcher applied 710 translations to each APK.

Before patching, audit the original APKs and validate the baseline:

    python tools/prepare_future_update.py input/*.apk --outdir audit
    python tools/validate_launcher_target.py audit/*.inventory.json

The validator deliberately fails if launcher version, package, ABI, or source APK hash differs. Do not bypass it for a new upstream release. For a future launcher version, inspect the new APKs, create translations_ptbr_vX_Y_Z.json, update data/config.json, then update data/launcher_version.json with the new version, source APK names, SHA-256 values, and ABIs. Add reviewed translations only; preserve older versioned dictionaries. Run all self-tests and verify both APKs before publishing.
