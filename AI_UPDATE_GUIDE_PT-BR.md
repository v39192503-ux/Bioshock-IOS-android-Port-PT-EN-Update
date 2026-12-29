# Guia de atualização para IA — BioShock Port PT-BR

Leia este documento antes de qualquer atualização. Este fork não oficial mantém a tradução PT-BR da interface/launcher do BioShock Port. Port original: FrenchFritheFish (https://youtube.com/@frenchfrithefish). Tradução e empacotamento: By VER40. Suporte do port original: https://discord.com/invite/XbbkNR3Rf.

## Regra principal: sempre os dois APKs
Toda atualização upstream deve processar e publicar juntos os dois APKs originais da mesma versão:
- ARM32 / 32 bits (identificar ABI real, normalmente armeabi-v7a).
- ARM64 / 64 bits (identificar ABI real, normalmente arm64-v8a).

Nunca presumir ABI pelo nome do arquivo. Auditar package, versionName, versionCode, ABI e bibliotecas. Se faltar APK, se as versões divergirem ou não for possível confirmar as arquiteturas, parar e pedir os arquivos corretos. Nunca publicar somente uma arquitetura.

## Preservação e auditoria
1. Guardar os APKs originais intocados em future-version/input/; trabalhar em cópias.
2. Calcular SHA-256 e registrar nomes originais.
3. Ler patch-kit/bioshock_patcher_project/README.md, FUTURE_UPDATE_GUIDE_PT-BR.md, data/config.json e data/launcher_version.json.
4. Executar tools/prepare_future_update.py nos dois APKs e revisar inventários e strings não traduzidas.
5. Confirmar que ambos são da mesma versão upstream e comparar ABIs/bibliotecas.
6. Não assumir compatibilidade com versão nova só porque a anterior funcionou.

Estrutura:
```text
future-version/
  input/       # APKs originais intocados
  audit/       # inventários e candidatos
  output/      # APKs PT-BR
  reports/     # relatórios e hashes
  release/     # changelog e assets
```

## Regras de tradução segura
- Traduzir somente textos visíveis no launcher/interface.
- Revisar cada candidato com contexto de classe/método e filtros de segurança.
- Não traduzir identificadores, chaves, caminhos, nomes de arquivos/pastas, extensões, URLs/URIs, intents, permissões, comandos, cheats, teclas, dispositivos, logs ou diagnósticos destinados ao desenvolvedor.
- Nunca fazer substituição global de palavras nem traduzir automaticamente todo o relatório de strings não traduzidas.
- Preservar placeholders (%s, %d, %f etc.), quebras de linha, espaços significativos, aspas, pontuação e fragmentos concatenados.
- Adicionar novas traduções em JSON versionado (translations_ptbr_vX_Y_Z.json), sem apagar glossários antigos; registrar o novo arquivo em data/config.json.
- Se houver DEX/AXML desconhecido, falha de segurança, alteração de método ou verify_dex falhar, parar. Não forçar flags nem contornar testes.

## Atualização universal e tradução automática
O workflow atual é **BioShock PT-BR universal update**. Ele não deve fixar versionName nem SHA-256 dos APKs upstream. Para cada atualização:
1. Receber exatamente dois APKs originais do mesmo lançamento.
2. Auditar package, versionName, ARM32/ARM64, assinatura e bibliotecas.
3. Descobrir textos novos no DEX, resources.arsc e XMLs binários em res/.
4. Reutilizar o glossário cumulativo e traduzir automaticamente apenas candidatos seguros.
5. Exigir zero strings seguras pendentes antes de gerar os APKs.
6. Manter textos ligados à lógica, comandos, chaves, caminhos e diagnósticos protegidos.
7. Se o formato DEX/AXML mudar ou qualquer teste falhar, interromper; nunca contornar verificações.

A tradução de strings novas usa um endpoint OpenAI-compatible. Configurar em GitHub Settings → Secrets and variables → Actions o secret **BIOSHOCK_TRANSLATION_API_KEY**. Opcionalmente, definir as variables BIOSHOCK_TRANSLATION_API_URL e BIOSHOCK_TRANSLATION_MODEL. A API pode gerar cobrança conforme o provedor/modelo. Sem chave, atualizações que não tenham strings novas ainda podem passar; se houver texto novo seguro, o workflow falha sem publicar APK incompleto.

A palavra “universal” significa adaptável a novas versões do mesmo BioShock Port e às estruturas suportadas, não a qualquer APK ou formato DEX futuro. O workflow exige ambos os APKs e atualiza o glossário versionado e o CHANGELOG_PT-BR.md.

## Assinatura: requisito crítico
Certificado estável esperado (SHA-256):
```text
aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50
```
A atualização por cima exige a chave privada original.
- Usar BIOSHOCK_SIGNING_KEY_B64 no GitHub Actions ou backup privado autorizado.
- Nunca gerar chave nova em atualização normal; nunca executar init-key --force.
- Nunca publicar signing_key.pem, ci-key.pem, tokens ou segredos no Git, source ZIP ou Release.
- Source público pode conter somente certificado público.
- Verificar os DOIS APKs finais contra o certificado esperado.
- Se a chave original não estiver disponível, parar e informar; não assinar com chave diferente silenciosamente.

## Testes obrigatórios nos dois APKs
- Selftest independente PASS.
- ZIP/APK íntegro.
- Assinatura v2 válida e certificado esperado.
- Package, versão e ABI documentados.
- Bibliotecas nativas preservadas byte a byte.
- Métodos/instruções/tabelas DEX e dados internos protegidos pelas verificações do patcher.
- Relatórios JSON revisados e hashes finais calculados.
- Nenhuma chave privada ou dado do jogo incluído.
Se qualquer teste falhar, não publicar. Distinguir teste automatizado de teste real em aparelho; nunca afirmar teste físico sem tê-lo feito.

## Padrão da Release
Repositório: https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update
Criar uma Release própria por versão, tag vX.Y.Z-ptbr. Conferir se a tag já existe.

Cada Release deve conter APK ARM32 PT-BR, APK ARM64 PT-BR, changelog PT-BR, inventários e relatórios individuais, source público atualizado sem chave privada, hashes SHA-256 e informação honesta sobre teste em aparelho.

O workflow existente é Actions → BioShock PT-BR universal update → Run workflow. Ele espera uma Release temporária com exatamente os dois APKs originais e uma tag de saída. Ler o YAML antes de executar e confirmar que aceita a baseline nova. Só considerar concluído após todos os checks e assets serem verificados.

## Modelo obrigatório de changelog
Manter CHANGELOG_PT-BR.md cumulativo na raiz, adicionando a versão mais nova no topo sem apagar histórico. Usar as mesmas notas na Release.

```markdown
## BioShock Port vX.Y.Z — PT-BR (AAAA-MM-DD)

### Novidades
- Base upstream atualizada para vX.Y.Z.
- Novas traduções revisadas: N (somente número medido).
- Melhorias de interface: ...

### APKs
- ARM32: nome exato do APK.
- ARM64: nome exato do APK.

### Verificações
- Selftest ARM32: PASS/FAIL.
- Selftest ARM64: PASS/FAIL.
- Assinatura/certificado: PASS/FAIL.
- Bibliotecas nativas: preservadas/divergência documentada.
- Teste em aparelho: realizado em [dispositivo/Android] ou não realizado.

### Integridade
- SHA-256 ARM32: ...
- SHA-256 ARM64: ...

### Créditos
- Port original: FrenchFritheFish.
- Tradução e empacotamento: By VER40.
```

Não inventar números, hashes, testes ou compatibilidade. Nomes dos APKs, tag, versão e changelog devem corresponder aos assets reais.

## Referência v0.9.55
Release de referência: https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/tag/v0.9.55-ptbr
Usar relatórios e assets reais dessa Release como referência. Não copiar contagens ou hashes antigos para nova versão.

## Checklist final
- [ ] Dois APKs originais da mesma versão recebidos e preservados.
- [ ] ABI real identificada em ambos.
- [ ] Auditoria e inventários concluídos.
- [ ] Novos textos revisados e glossário versionado atualizado.
- [ ] Baseline, testes e workflow atualizados se necessário.
- [ ] Dois APKs PT-BR gerados.
- [ ] Ambos passaram nos testes e assinatura estável.
- [ ] Bibliotecas nativas preservadas.
- [ ] SHA-256 de ambos registrado.
- [ ] CHANGELOG_PT-BR.md atualizado sem apagar histórico.
- [ ] APKs, source público e relatórios publicados na mesma Release.
- [ ] URL e assets da Release confirmados.
- [ ] Teste em aparelho declarado com honestidade.

**Nenhuma atualização está completa enquanto ARM32 e ARM64 não estiverem traduzidos, verificados e publicados juntos.**

## Documentação obrigatória por versão e identidade de assinatura

Em toda atualização, sem exceção, atualizar `APK_ASSINATURA_E_HISTORICO_PT-BR.md` e anexar à Release `ASSINATURA-vX.Y.Z-PT-BR.md`. Registrar os nomes exatos dos APKs originais e finais, SHA-256 de cada arquivo, package, versionName, versionCode, ABI, fingerprint SHA-256 do certificado, resultado de assinatura v2, self-tests, preservação byte a byte das bibliotecas nativas e situação do teste em aparelho. Não registrar nem publicar chave privada, senha ou valor de secrets.

O fingerprint único e obrigatório em ARM32 e ARM64 e em todas as versões compatíveis é `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`. A chave privada original é recuperada exclusivamente pelo secret GitHub Actions `BIOSHOCK_SIGNING_KEY_B64`. O certificado público serve apenas para verificar, não para assinar. Nunca criar outra chave para uma atualização normal. Se a assinatura dos dois APKs não corresponder exatamente ao fingerprint, interromper a publicação.

A mesma assinatura é necessária para atualização sobre instalações existentes, mas não basta por si só: package e regras de versionCode também precisam permitir a atualização. Não re-assinar APKs upstream diretamente nem misturar variantes ARM32/ARM64 de versões diferentes.

## Linha histórica de certificados — não misturar

A auditoria retroativa das Releases confirmou a identidade atual `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50` em 26 APKs PT-BR de v0.7.97 a v0.9.76. Sete assets legados de v0.7.14/v0.7.15 usam o certificado anterior `9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b`. Esses APKs antigos devem permanecer intactos: reassiná-los com o certificado atual impediria atualização por cima para quem tem a versão legada instalada. Todas as novas atualizações devem usar a identidade atual, em ambos os APKs. A igualdade do certificado não substitui a verificação de package e versionCode.


## Organização obrigatória do repositório e das Releases (regra permanente)

Em toda atualização futura, manter a mesma estrutura por versão usada em `release-artifacts/v0.9.76/` e `release-artifacts/v0.9.81/`. Não espalhar JSONs, relatórios, arquivos de assinatura ou snapshots de source na raiz nem como dezenas de assets individuais da Release.

### Estrutura fixa no Git

```text
release-artifacts/
  vX.Y.Z/
    README.md
    CHANGELOG-vX.Y.Z-PT-BR.md
    ASSINATURA-vX.Y.Z-PT-BR.md
    SHA256SUMS.txt
    reports/
      original-audit/
      final-audit/
      patcher/
    source/
      BioShock-PTBR-patcher-source-vX.Y.Z.zip
```

- `original-audit/`: inventários e arquivos untranslated dos APKs originais.
- `final-audit/`: inventários e cobertura depois de atualizar o glossário.
- `patcher/`: relatórios JSON de cada APK final.
- `source/`: ZIP público do patcher e da documentação usados na versão.
- README da pasta: índice, descrição dos arquivos, nomes dos APKs, link da Release e declaração de teste em aparelho.
- SHA256SUMS.txt: hashes exatos dos dois APKs publicados.
- Não versionar os APKs nessa pasta; eles ficam como assets da GitHub Release e em armazenamento local do usuário. Não incluir APK original, dados do jogo, chave privada, PEM privado, token ou secret.

### Padrão fixo da GitHub Release

A Release pública deve conter somente três assets:
1. APK PT-BR ARM32.
2. APK PT-BR ARM64.
3. Um único ZIP de suporte, chamado `BioShock-PTBR-support-vX.Y.Z.zip`, contendo changelog, relatório de assinatura, hashes, relatórios e snapshot do source.

O changelog completo pode ficar também no texto da Release. Não anexar inventários, untranslated JSONs, relatórios JSON, assinatura e source ZIP como assets separados. Isso evita uma lista extensa e mantém os downloads principais evidentes.

### Fluxo automático obrigatório

1. Criar `release-artifacts/vX.Y.Z/` durante o workflow.
2. Copiar os inventários da auditoria original para `reports/original-audit/`.
3. Copiar os inventários e resultados da auditoria final para `reports/final-audit/`.
4. Copiar os relatórios de aplicação para `reports/patcher/`.
5. Copiar changelog, assinatura, hashes e source ZIP para a pasta da versão.
6. Gerar README da pasta e ZIP único de suporte.
7. Fazer commit da pasta `release-artifacts/vX.Y.Z/` no branch principal, preservando todas as pastas e versões antigas.
8. Publicar apenas os dois APKs e o ZIP único de suporte na Release.
9. Verificar via API/CLI que existem exatamente esses três assets, com tamanho e digest válidos.
10. Nunca apagar nem sobrescrever os arquivos históricos de versões anteriores.

### Limpeza e segurança

- A pasta temporária `future-version/` é de trabalho do workflow e não deve ser commitada.
- Não mover arquivos para a raiz só para facilitar a publicação.
- Não apagar relatórios históricos ou releases anteriores.
- Antes de remover um asset redundante de uma Release, confirmar que o mesmo conteúdo está salvo na pasta versionada do repositório ou dentro do ZIP de suporte.
- Manter o source ZIP livre de `ci-key.pem`, `signing_key.pem`, arquivos de ambiente e segredos.
- Se a criação do arquivo, commit, upload ou verificação falhar, interromper a publicação e registrar o erro; não declarar organização concluída.

## Mudança de package upstream — v0.9.100

A auditoria do par upstream v0.9.100 identificou `com.bioshockport.app`, enquanto a Release PT-BR v0.9.93 usa `com.bioshockport.cloud`. A partir dessa versão, o validador exige que ARM32 e ARM64 tenham o mesmo package, mas não fixa o identificador histórico. Esta mudança de package é incompatível com atualização por cima da instalação anterior: o APK v0.9.100 será instalado como aplicativo separado e não substituirá a instalação `com.bioshockport.cloud`. Não alterar o package no manifesto para tentar forçar migração. Registrar a diferença em changelog e documentação da Release.


### Compatibilidade com a instalação VER40 v0.9.93

Para atualizar por cima da versão `BioShock Port cloud v0.9.93`, preserve o package `com.bioshockport.cloud` e a assinatura VER40. As upstreams v0.9.100+ usam `com.bioshockport.app`; o workflow converte de forma controlada o package/authority do APK para a identidade antiga antes de aplicar o patch. O versionCode da v0.9.102 é 1002, superior ao 993 instalado. Não crie uma chave nova nem altere o package para `com.bioshockport.app` nesta linha de release.
