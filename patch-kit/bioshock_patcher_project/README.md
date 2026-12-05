# BioShock Port Patcher — launcher em PT-BR, nome do app e assinatura fixa

Ferramenta em Python puro (sem Android SDK, sem apktool) que pega o APK de **qualquer versão** do
BioShock Port (32 ou 64 bits) e gera um APK novo com:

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

## Para uma versão nova (fluxo recomendado)
1. `python3 patch_apk.py patch NOVO.apk --outdir out` — já aplica tudo o que existe.
2. `python3 patch_apk.py untranslated NOVO.apk --out novos.json` — lista textos de interface que
   ainda não têm tradução. Entradas com `"risky"` preenchido **nunca** devem ser traduzidas.
3. Traduza só frases de interface para `data/translations_ptbr_vX_Y_Z.json` (formato
   `{"texto em inglês": "tradução"}`) e adicione o arquivo em `translation_files` no `data/config.json`.
4. Rode o passo 1 de novo e depois `tests/selftest.py`.

## Como a tradução fica segura (não mexe nas configurações)
- Só troca o **conteúdo de textos de interface** dentro do `.dex`. Classes, métodos, chaves de
  configuração (`hud_upscale`, `pad_map`...) e código nativo não mudam.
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
- A chave está em `signing/signing_key.pem` + `signing_cert.pem`. **Faça backup e nunca gere outra.**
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
