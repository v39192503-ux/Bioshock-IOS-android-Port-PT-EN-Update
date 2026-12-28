## BioShock Port v0.9.100 — PT-BR (2026-12-28)

### Novidades
- Patcher adaptável à versão detectada nos APKs originais; sem hash de versão fixado no workflow.
- Tradução aplicada aos textos reconhecidos no DEX, resources.arsc e XMLs binários de res.
- Glossário versionado atualizado com traduções PT-BR revisadas; textos protegidos permaneceram intactos.
- XMLs de recursos não suportados: 0.

### Compatibilidade do aplicativo
- O package Android upstream mudou de `com.bioshockport.cloud` (v0.9.93) para `com.bioshockport.app` (v0.9.100).
- Esta versão não atualiza por cima da instalação anterior; instale-a separadamente. O package do manifesto foi preservado, sem alteração forçada.

### APKs
- BioShock-Port-cloud-v0.9.100-32bit-PT-BR-VER40.apk
- BioShock-Port-cloud-v0.9.100-64bit-PT-BR-VER40.apk

### Traduções aplicadas
- BioShock-Port-v0.9.100-PT-BR.apk.report.json: 850 DEX strings
- BioShock-Port-v0.9.100-64bit-PT-BR.apk.report.json: 850 DEX strings
- BioShock-Port-v0.9.100-PT-BR.apk.report.json: resources.arsc=1; res XML=0
- BioShock-Port-v0.9.100-64bit-PT-BR.apk.report.json: resources.arsc=1; res XML=0

### Verificações
- Par ARM32 + ARM64 da mesma versão: validado.
- Selftests independentes: executados para ambos os APKs.
- Assinatura estável do projeto: verificada.
- Bibliotecas nativas: preservadas.
- Strings seguras não traduzidas: 0.
- Strings protegidas por possível uso lógico: 58 (mantidas sem alteração).
- Teste em aparelho: não realizado pelo workflow.

### Integridade
- SHA-256 BioShock-Port-cloud-v0.9.100-32bit-PT-BR-VER40.apk: 70aa5f3b4e46bc4d6f6836efd8bbe694efd43185c43054f364571ec4e5692584
- SHA-256 BioShock-Port-cloud-v0.9.100-64bit-PT-BR-VER40.apk: bbe8bc7c0f7869364cc1398c83ca8b4a77b664fa52ab818783ee80d7bd0bed4b

### Créditos
- Port original: FrenchFritheFish.
- Tradução e empacotamento: By VER40.
