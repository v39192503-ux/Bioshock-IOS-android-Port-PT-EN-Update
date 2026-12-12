# Histórico de atualizações — BioShock Port PT-BR

Este arquivo é cumulativo. Em cada atualização, adicionar uma nova seção no topo e preservar todas as versões anteriores. Os mesmos dados devem aparecer nas notas da GitHub Release.

## Ferramenta de tradução universal — 2026-12-12

### Melhorias do patcher
- Removida a dependência de uma baseline fixa de SHA-256/versionName no workflow de atualização.
- Criado validador de par que identifica e exige ARM32 + ARM64 da mesma versão do BioShock Port.
- Auditoria ampliada para textos do DEX, resources.arsc e XMLs binários compatíveis em res/.
- Criado fluxo opcional de tradução automática de strings seguras via API OpenAI-compatible.
- Adicionada validação de cobertura: nenhuma string segura pendente permite publicação.
- Mantidos bloqueios para strings ligadas à lógica, identificadores, comandos e diagnósticos.
- Workflow preparado para atualizar glossário versionado, changelog, relatórios e Release conjunta.

### Configuração necessária
- Secret GitHub Actions: BIOSHOCK_TRANSLATION_API_KEY (quando houver strings novas seguras).
- Secret de assinatura existente: BIOSHOCK_SIGNING_KEY_B64.
- O uso da API de tradução pode gerar cobrança conforme provedor/modelo.

### Teste técnico desta alteração
- Auditoria real dos APKs BioShock Port v0.9.55 ARM32 e ARM64: executada.
- Detecção de package, versão e ABI: PASS para o par v0.9.55.
- Teste de reescrita dos pools de resources.arsc: executado nas duas variantes.
- Teste completo de assinatura/build via GitHub Actions: pendente de execução após o commit.
- Teste de instalação em aparelho: não realizado.

---

## BioShock Port cloud v0.9.55 — PT-BR

### Publicação
- Release: https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/tag/v0.9.55-ptbr
- Tag: v0.9.55-ptbr

### Arquivos
- APK ARM32 / 32 bits — BioShock-Port-cloud-v0.9.55-32bit-PT-BR-VER40.apk
- APK ARM64 / 64 bits — BioShock-Port-cloud-v0.9.55-64bit-PT-BR-VER40.apk
- Source público do patcher e relatórios incluídos na Release.

### Alterações registradas
- Base atualizada para BioShock Port cloud v0.9.55.
- Variantes ARM32 e ARM64 traduzidas para PT-BR.
- Relatórios individuais e documentação de publicação incluídos.

### Verificações e ressalvas
- Selftests estruturais foram executados nos dois APKs.
- Assinatura do projeto e integridade estrutural foram verificadas.
- Teste de instalação/execução em aparelho não foi realizado nesta publicação.
- Consultar os relatórios anexados à Release para números, hashes e detalhes técnicos exatos; não reutilizar esses valores em versões futuras.

### Créditos
- Port original: FrenchFritheFish.
- Tradução e empacotamento: By VER40.

---

## Modelo para próximas versões

Copiar este modelo para o topo do arquivo, preencher somente com dados medidos e manter o histórico abaixo:

```markdown
## BioShock Port vX.Y.Z — PT-BR (AAAA-MM-DD)

### Novidades
- Base upstream atualizada para vX.Y.Z.
- Novas traduções revisadas: N.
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
