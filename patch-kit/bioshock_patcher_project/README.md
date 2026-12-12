# BioShock Port Patcher — launcher em PT-BR, nome do app e assinatura fixa

Ferramenta em Python puro (sem Android SDK, sem apktool) que processa APKs ARM32 e ARM64 de novas versões do mesmo BioShock Port, desde que package e formatos internos sejam compatíveis, e gera APKs novos com:

1. **Launcher traduzido para PT-BR** (menus, gráficos, texturas HD, controles, salvamentos, cheats...).
2. **Nome do app corrigido** (`BioShock Port (cloud)` → `BioShock`).
3. **Mesma assinatura sempre** (chave em `signing/`), então uma versão atualiza por cima da outra.
4. **Verificações automáticas** antes de gravar o APK (se algo falhar, o APK não é gerado).

## Uso rápido
```bash
pip install -r requirements.txt            # só precisa do pacote "cryptography"
python3 patch_apk.py patch NOVO-64bit.apk NOVO-32bit.apk --outdir out
python3 tests/selftest.py NOVO-64bit.apk   # confere o resultado de forma independente
```
Saída: `out/<nome>-PT-BR.apk` + `out/reports/<nome>.report.json` (o que foi traduzido e o que foi pulado, e por quê).

Outros comandos: `inspect`, `untranslated`, `extract-translations`, `check-sig`, `init-key`
(veja `python3 patch_apk.py --help`).

## Atualização universal (novas versões do BioShock Port)
O patcher reutiliza os glossários cumulativos e identifica a versão/ABI diretamente nos APKs. O workflow GitHub Actions `BioShock PT-BR universal update`:

1. Exige um par ARM32 + ARM64 da mesma versão e pacote.
2. Audita DEX, resources.arsc e XMLs binários em res/.
3. Detecta strings novas ainda não traduzidas.
4. Gera um modelo JSON gratuito com os textos seguros pendentes e disponibiliza-o como artefato do workflow.
5. Se houver textos novos, interrompe a publicação com segurança. Revise/traduza o JSON manualmente, adicione-o a `data/`, registre-o em `data/config.json`, faça commit e execute novamente o workflow com uma nova tag de saída.
6. Valida placeholders, espaços, quebras de linha, aspas e parênteses e bloqueia a publicação se ainda houver strings seguras sem tradução.
7. Aplica o glossário nos dois APKs, executa os self-tests, confere assinatura e bibliotecas nativas.
8. Atualiza o changelog e publica os dois APKs juntos.

**Modo gratuito:** não exige chave de API, cartão ou serviço de tradução pago. Textos novos são exportados para revisão humana/assistida; o workflow nunca inventa traduções nem publica APK incompleto. Se não houver strings novas seguras, o fluxo segue automaticamente.
“Universal” significa adaptável a novas versões deste BioShock Port enquanto package e formatos internos forem compatíveis. DEX/AXML desconhecido, ABI inesperada ou falha de verificação interrompe o processo com segurança; não se deve forçar o patch.

## Como a tradução fica segura (não mexe nas configurações)
- Só altera o **conteúdo de strings de interface** em DEX, `resources.arsc` e XMLs binários compatíveis em `res/`. Classes, métodos, chaves de configuração (`hud_upscale`, `pad_map`...) e código nativo não mudam.
- Antes de traduzir, cada texto passa por filtros:
  - lista `never_translate` (nomes de idiomas, `Off`, `OK`, comandos do console como `Fly`/`Walk`, tecla `Delete`);
  - texto parecido com identificador/chave/arquivo/URL é ignorado;
  - texto que o código **compara, usa como chave, nome de arquivo, URI, log ou extra** é ignorado
    (análise de bytecode com rastreio de registradores: `bioshock_patcher/safety.py`);
  - texto também usado por bibliotecas (ex.: `SDLActivity`) é ignorado;
  - a tradução precisa manter `%s/%d`, `\n`, espaços das pontas, aspas e parênteses (os textos são
    pedaços concatenados com valores em tempo de execução, ex. `"Excluir " + nome`).
- Depois de gerar, `verify_dex` reabre o arquivo e compara cada método, instrução e tabela com o original.

## Assinatura (importante)
- A chave privada original precisa ser mantida em backup seguro e fornecida ao workflow pelo secret `BIOSHOCK_SIGNING_KEY_B64`; ela não fica no source público. O certificado público está em `signing/signing_cert.pem`. **Nunca gere outra chave numa atualização normal.**
  Chave diferente = Android recusa atualizar por cima (precisa desinstalar).
- Esquema v2 (minSdk 29 no port, então v1 não é necessário). Se um dia `minSdk < 24`, o aviso aparece.
- `init-key` recusa sobrescrever uma chave existente.

## Estrutura
```
patch_apk.py                  CLI
bioshock_patcher/dexio.py     leitor/reescritor de dex (reordena tabela de strings, refaz índices, checksum)
bioshock_patcher/axml.py      troca de strings no AndroidManifest.xml / resources.arsc
bioshock_patcher/apkio.py     zip alinhado + assinatura APK v2 + verificação
bioshock_patcher/safety.py    análise de segurança das strings
bioshock_patcher/translate.py carregamento/filtro das traduções
data/config.json              configurações (nomes, listas de exclusão, arquivos de tradução)
data/translations_ptbr_base.json   261 pares do v0.7.15 PT-EN (tabela LocaleStrings original)
data/translations_ptbr_extra.json  tradução própria dos textos novos (gerado por data/build_extra.py)
tests/selftest.py             verificação independente
```

## Limites conhecidos
- Não testado em aparelho (só verificação estrutural por script). Se o launcher fechar ao abrir, informe a tela.
- Textos de relatório/diagnóstico (corpo do relatório de bug, log de crash) ficam em inglês de propósito,
  para o desenvolvedor conseguir ler.
- Dex versões 035–039 sem container; seção desconhecida → o patcher para com erro claro em vez de gravar algo quebrado.


## Baseline version pinned: BioShock launcher 0.9.34

The published PT-BR patch is specifically based on the original upstream launcher 0.9.34 (package com.bioshockport.cloud). Exact source APK SHA-256 values and ABIs are recorded in data/launcher_version.json. The version-specific glossary is data/translations_ptbr_v0_9_34.json (118 entries); with cumulative glossaries, the patcher applied 710 translations to each APK.

Before patching, audit the original APKs and validate the baseline:

    python tools/prepare_future_update.py input/*.apk --outdir audit
    python tools/validate_launcher_target.py audit/*.inventory.json

The validator deliberately fails if launcher version, package, ABI, or source APK hash differs. Do not bypass it for a new upstream release. For a future launcher version, inspect the new APKs, create translations_ptbr_vX_Y_Z.json, update data/config.json, then update data/launcher_version.json with the new version, source APK names, SHA-256 values, and ABIs. Add reviewed translations only; preserve older versioned dictionaries. Run all self-tests and verify both APKs before publishing.
