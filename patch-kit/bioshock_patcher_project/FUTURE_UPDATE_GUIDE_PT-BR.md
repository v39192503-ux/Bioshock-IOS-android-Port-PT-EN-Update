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


## Fluxo universal atualizado

O workflow atual valida o par de APKs pela versão e ABI detectadas, sem fixar hash ou versionName de uma versão antiga. Use:

```bash
python tools/prepare_future_update.py input/*.apk --outdir audit
python tools/validate_apk_pair.py audit/*.inventory.json
python tools/export_manual_translations.py --candidate-files audit/*.untranslated.json --version VERSION_DETECTADA --outdir manual-review
# Revise o JSON exportado, preencha todas as traduções seguras e copie-o para data/.
# Registre o arquivo em data/config.json -> translation_files antes de continuar.
python tools/prepare_future_update.py input/*.apk --outdir audit-final
python tools/check_translation_coverage.py audit-final/*.untranslated.json
```

O fluxo padrão é gratuito e não usa API externa. Quando houver strings seguras novas, o GitHub Actions gera um artefato com um JSON-modelo vazio e interrompe a publicação. Traduza/revise os valores, mantenha as chaves originais, copie o JSON preenchido para data/, registre o caminho em data/config.json -> translation_files, faça commit e execute novamente o workflow usando uma nova tag de saída. Entradas protegidas/risky permanecem intactas. O patcher aplica glossários nos DEX, resources.arsc e XMLs binários compatíveis em res/. Se a estrutura mudar, o processo para e exige adaptação/testes antes de publicar.

Não é necessário configurar BIOSHOCK_TRANSLATION_API_KEY, cartão ou serviço pago. Nunca coloque a chave privada de assinatura no repositório, no APK ou no source ZIP.

## Documentação obrigatória por versão e identidade de assinatura

Em toda atualização, sem exceção, atualizar `APK_ASSINATURA_E_HISTORICO_PT-BR.md` e anexar à Release `ASSINATURA-vX.Y.Z-PT-BR.md`. Registrar os nomes exatos dos APKs originais e finais, SHA-256 de cada arquivo, package, versionName, versionCode, ABI, fingerprint SHA-256 do certificado, resultado de assinatura v2, self-tests, preservação byte a byte das bibliotecas nativas e situação do teste em aparelho. Não registrar nem publicar chave privada, senha ou valor de secrets.

O fingerprint único e obrigatório em ARM32 e ARM64 e em todas as versões compatíveis é `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`. A chave privada original é recuperada exclusivamente pelo secret GitHub Actions `BIOSHOCK_SIGNING_KEY_B64`. O certificado público serve apenas para verificar, não para assinar. Nunca criar outra chave para uma atualização normal. Se a assinatura dos dois APKs não corresponder exatamente ao fingerprint, interromper a publicação.

A mesma assinatura é necessária para atualização sobre instalações existentes, mas não basta por si só: package e regras de versionCode também precisam permitir a atualização. Não re-assinar APKs upstream diretamente nem misturar variantes ARM32/ARM64 de versões diferentes.

## Linha histórica de certificados — não misturar

A auditoria retroativa das Releases confirmou a identidade atual `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50` em 26 APKs PT-BR de v0.7.97 a v0.9.76. Sete assets legados de v0.7.14/v0.7.15 usam o certificado anterior `9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b`. Esses APKs antigos devem permanecer intactos: reassiná-los com o certificado atual impediria atualização por cima para quem tem a versão legada instalada. Todas as novas atualizações devem usar a identidade atual, em ambos os APKs. A igualdade do certificado não substitui a verificação de package e versionCode.


## Organização de arquivos por versão — obrigatória em toda atualização

A organização do repositório é parte da entrega. Reutilize exatamente o padrão de `release-artifacts/v0.9.76/` e `release-artifacts/v0.9.81/`; não crie uma nova convenção em cada versão.

Para cada versão detectada, crie `release-artifacts/vX.Y.Z/` com:
- `README.md` como índice e manifesto.
- `CHANGELOG-vX.Y.Z-PT-BR.md`.
- `ASSINATURA-vX.Y.Z-PT-BR.md`.
- `SHA256SUMS.txt` com os hashes dos dois APKs publicados.
- `reports/original-audit/` com inventários e candidatos dos APKs originais.
- `reports/final-audit/` com inventários e arquivos de cobertura da auditoria final.
- `reports/patcher/` com os relatórios JSON ARM32 e ARM64.
- `source/` com o snapshot público ZIP do patcher e documentação.

Os APKs não devem ser commitados em `release-artifacts/`; devem ficar nos assets da Release e no destino local solicitado. Não incluir APKs upstream, arquivos do jogo, segredos nem chave privada no Git ou no ZIP público.

A Release deve ficar enxuta e ter exatamente três assets: APK ARM32, APK ARM64 e `BioShock-PTBR-support-vX.Y.Z.zip`. Esse ZIP reúne changelog, relatório de assinatura, hashes, relatórios e source ZIP. Não anexar dezenas de JSONs individualmente.

O workflow deve montar a pasta da versão, criar README e ZIP de suporte, fazer commit no branch principal sem modificar pastas históricas e só então publicar. No fim, verificar que a Release tem exatamente os três assets esperados e que os relatórios continuam acessíveis no repositório. A pasta temporária `future-version/` não deve ser commitada.


## Compatibilidade com instalações BioShock Port cloud v0.9.93

A partir da upstream v0.9.100, o package mudou para `com.bioshockport.app`. Para atualizações da linha VER40 instalada como `com.bioshockport.cloud`, não basta assinar com o mesmo certificado: o package também precisa permanecer igual. O utilitário `tools/restore_legacy_package.py` restaura o package Android e a autoridade do provedor de logs para `com.bioshockport.cloud`, preserva o `versionName`/`versionCode` upstream e exige `versionCode` maior que 993. Também atualiza o nome de pacote gravado no cabeçalho de `resources.arsc`.

O workflow executa essa transformação antes da auditoria, aplica o glossário PT-BR versionado e assina com `BIOSHOCK_SIGNING_KEY_B64`. Nunca assine com uma chave temporária. A instalação por cima só é compatível se o certificado final for exatamente `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`.

A tradução v0.9.102 está em `data/translations_ptbr_v0_9_102.json`. Candidatos novos ainda não incluídos no glossário devem ser revisados em contexto antes de traduzir; fragmentos concatenados, mensagens de diagnóstico e termos usados pelo código não devem ser traduzidos cegamente.
