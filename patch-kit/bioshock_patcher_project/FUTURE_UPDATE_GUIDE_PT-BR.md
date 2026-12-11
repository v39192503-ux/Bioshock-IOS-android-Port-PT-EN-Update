# Guia de atualização futura — BioShock Port PT-BR

Este guia deve ser entregue junto com o source para qualquer IA ou pessoa que vá atualizar o patch para uma versão nova do BioShock Port.

## Objetivo

Receber um ou mais APKs originais novos, traduzir somente os textos visíveis do launcher/port, preservar o comportamento do jogo e produzir APKs assinados com a mesma chave do projeto.

O source não é um tradutor genérico de APKs. Ele é específico para o BioShock Port e usa análise de bytecode para bloquear substituições que poderiam alterar configurações, caminhos, comandos ou nomes de arquivos.

## Primeiro passo: nunca trabalhar no APK original

Crie uma pasta de trabalho e preserve os APKs originais sem modificá-los:

```text
future-version/
  input/       APKs originais recebidos
  audit/       inventários e candidatos
  output/      APKs finais
  reports/     relatórios do patcher
```

Confira o tipo e o hash do arquivo. Não use o nome do APK para presumir a arquitetura.

## Preparação automática da auditoria

Dentro de `bioshock_patcher_project`, execute:

```bash
python3 -m pip install -r requirements.txt
python3 tools/prepare_future_update.py \
  ../future-version/input/NOVO-64bit.apk \
  ../future-version/input/NOVO-32bit.apk \
  --outdir ../future-version/audit
```

O script gera, para cada APK, dois arquivos:

- `*.inventory.json`: SHA-256, tamanho, package, versionName, minSdk, targetSdk, ABI, assinatura, bibliotecas nativas e estrutura DEX.
- `*.untranslated.json`: candidatos que não estão no glossário atual.

Compare os inventários das arquiteturas. As bibliotecas correspondentes devem ser iguais entre o APK original e o APK final.

## Como revisar menus novos

Leia `*.untranslated.json` e classifique cada entrada:

1. **Texto visível do launcher:** pode receber tradução.
2. **Chave, identificador ou valor interno:** não traduzir.
3. **Nome de arquivo, pasta, extensão, intent, permissão ou URI:** não traduzir.
4. **Comando de console, cheat, nome de tecla, botão físico ou dispositivo:** normalmente não traduzir.
5. **Relatório de crash, log ou diagnóstico para o desenvolvedor:** manter em inglês, salvo decisão explícita.
6. **Texto usado simultaneamente pelo launcher e pelo código do jogo/biblioteca:** não forçar tradução.

Para confirmar o contexto, use `patch_apk.py inspect`, revise o relatório de segurança e procure a string no método/classe correspondente. Não traduza uma entrada apenas porque ela parece uma palavra comum. `start`, `play`, `Native`, `AutoSave` e `Deleted`, por exemplo, podem ser tokens internos.

## Adicionando traduções novas

Copie `data/translations_ptbr_future_template.json` para um nome versionado:

```text
data/translations_ptbr_v0_9_0.json
```

Use pares JSON em que a chave é exatamente a string inglesa encontrada no DEX. Preserve rigorosamente:

- `%s`, `%d`, `%f`, `%.1f` e outros placeholders.
- `\\n`, espaços no começo e no fim.
- Aspas, parênteses, dois-pontos e separadores.
- Reticências Unicode `…` quando fizerem parte da string.
- Fragmentos que são concatenados em tempo de execução.

Exemplo:

```json
{
  "Start the game": "Iniciar o jogo",
  "Restart to apply?": "Reiniciar para aplicar?",
  "Progress since your last save will be lost.": "O progresso desde o último salvamento será perdido."
}
```

Adicione o novo arquivo no final de `translation_files` em `data/config.json`. Arquivos anteriores não devem ser apagados, porque versões novas podem reutilizar textos antigos.

## Aplicação e verificação

Execute o patch nos APKs originais:

```bash
python3 patch_apk.py patch \
  ../future-version/input/NOVO-64bit.apk \
  ../future-version/input/NOVO-32bit.apk \
  --outdir ../future-version/output
```

Depois execute o teste independente para cada APK original:

```bash
python3 tests/selftest.py ../future-version/input/NOVO-64bit.apk
python3 tests/selftest.py ../future-version/input/NOVO-32bit.apk
```

O teste deve mostrar `PASS` em todas as linhas. Verifique os relatórios em `output/reports/` e confirme que qualquer item pulado foi pulado por uma razão válida.

Confira a assinatura dos resultados:

```bash
python3 patch_apk.py check-sig ../future-version/output/NOVO-64bit-PT-BR.apk
python3 patch_apk.py check-sig ../future-version/output/NOVO-32bit-PT-BR.apk
```

O certificado precisa continuar com SHA-256:

```text
aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50
```

## Quando o APK novo tiver menus completamente novos

Se o menu novo usa as mesmas classes do launcher e o mesmo formato DEX, normalmente basta criar um JSON de traduções e atualizar `config.json`.

Se aparecem muitos candidatos novos, primeiro faça a auditoria e não traduza tudo automaticamente. Crie um novo arquivo versionado, por exemplo `translations_ptbr_v0_9_0.json`, documente cada grupo de menu no changelog e aplique novamente.

Se aparecer `Unsupported`, seção DEX desconhecida, método alterado ou falha em `verify_dex`, pare. Não remova classes, não recompile com outra ferramenta e não force `allow_translate`. A IA deve analisar a estrutura nova, fazer uma alteração mínima em `dexio.py`/`safety.py`, acrescentar um teste de regressão e só então prosseguir.

Se o package name, versionCode ou ABI mudarem, registre a mudança. Não altere esses valores para “fazer caber”. Se o APK reconstruído ficar maior que o original, não remova dados funcionais; o patch deve parar e explicar a incompatibilidade.

## Assinatura e atualização por cima

A atualização por cima exige o mesmo `signing_key.pem`. O arquivo privado nunca deve ser publicado no GitHub. O pacote público inclui apenas o certificado e instruções para copiar a chave a partir de um backup local seguro.

Nunca rode:

```bash
python3 patch_apk.py init-key --force
```

Se a chave privada for perdida, uma nova chave não será compatível com instalações anteriores. Nesse caso, o usuário terá de desinstalar a versão anterior e instalar a nova, depois de fazer backup dos saves.

## Entrega recomendada

Para cada atualização, entregue:

- APK ARM64 e APK ARM32 separados.
- Inventário dos APKs originais.
- Relatórios JSON do patcher.
- Changelog da versão.
- Novo arquivo JSON de traduções.
- Source público sem chave privada.
- Source local privado com a chave, guardado fora do GitHub.
- Hash SHA-256 de cada APK e pacote.
- Declaração informando que o teste em aparelho foi ou não executado.


## Baseline version pinned: BioShock launcher 0.9.34

The published PT-BR patch is specifically based on the original upstream launcher 0.9.34 (package com.bioshockport.cloud). Exact source APK SHA-256 values and ABIs are recorded in data/launcher_version.json. The version-specific glossary is data/translations_ptbr_v0_9_34.json (118 entries); with cumulative glossaries, the patcher applied 710 translations to each APK.

Before patching, audit the original APKs and validate the baseline:

    python tools/prepare_future_update.py input/*.apk --outdir audit
    python tools/validate_launcher_target.py audit/*.inventory.json

The validator deliberately fails if launcher version, package, ABI, or source APK hash differs. Do not bypass it for a new upstream release. For a future launcher version, inspect the new APKs, create translations_ptbr_vX_Y_Z.json, update data/config.json, then update data/launcher_version.json with the new version, source APK names, SHA-256 values, and ABIs. Add reviewed translations only; preserve older versioned dictionaries. Run all self-tests and verify both APKs before publishing.
