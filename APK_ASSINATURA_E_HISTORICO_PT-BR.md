# Histórico de APKs e identidade de assinatura — BioShock PT-BR | By VER40

# Registro de APKs e assinatura — BioShock Port v0.9.76 PT-BR

## Identidade de assinatura
- Certificado SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Fingerprint esperado e obrigatório em todas as variantes: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- GitHub Actions secret usado para recuperar a chave privada: `BIOSHOCK_SIGNING_KEY_B64` (o valor nunca é publicado).
- ARM32 e ARM64 foram verificados contra o mesmo certificado público.
- Assinatura v2 validada pelo patcher; não foi gerada chave nova.

## APKs originais recebidos
- BioShock-Port-cloud-v0.9.76-64bit.apk — SHA-256: 0ba01d3a58dec41d9f33e87a01c6e752e55e13b93e5ca96e5432c9fd1a78fde8
- BioShock-Port-cloud-v0.9.76.apk — SHA-256: dda9725e5861444de9d3a5bd56a18c63fab5e14d9ecd81ed00c2e8fb94f58b2e

## APKs PT-BR publicados
- BioShock-Port-cloud-v0.9.76-64bit-PT-BR-VER40.apk — SHA-256: ea561282a2f569d2020194c2dc3cb8441baca6f1d29ef461bd04f0d6534e8539
- BioShock-Port-cloud-v0.9.76-32bit-PT-BR-VER40.apk — SHA-256: eb7eda9d3fc56e365bec44518a005f74ffd1d2ba7eef8c6ccdf1adc4e9fab974

## Garantias e limites
- Package, versionName, versionCode e ABI foram auditados.
- Bibliotecas nativas preservadas byte a byte.
- A mesma identidade de assinatura permite atualização sobre instalações compatíveis assinadas com este certificado.
- Não garante compatibilidade entre APKs de package/versionCode diferentes nem entre instalações assinadas por outra chave.
- Teste de instalação em aparelho: não realizado nesta execução.
- Chave privada, senha e conteúdo do secret não são incluídos neste documento, no Git ou na Release.

## Procedimento para próxima atualização
1. Usar exatamente o par ARM32 + ARM64 da mesma versão upstream.
2. Manter `BIOSHOCK_SIGNING_KEY_B64` no GitHub Actions.
3. Conferir o fingerprint acima nos dois APKs finais.
4. Nunca gerar nova chave nem publicar APK se a validação falhar.
5. Acrescentar nova seção neste histórico e anexar este relatório à Release.

---

Este registro é cumulativo. Cada release ARM32/ARM64 deve anexar seu relatório individual de assinatura, hashes e verificações. Não inserir segredos neste arquivo.

## Identidade estável do projeto
- Fingerprint SHA-256 do certificado público: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`.
- Secret GitHub Actions: `BIOSHOCK_SIGNING_KEY_B64` (somente nome; valor secreto nunca é exportado).
- Certificado público: `patch-kit/bioshock_patcher_project/signing/signing_cert.pem`.
- A chave privada não pertence ao repositório público.
- As duas arquiteturas e todas as versões atualizadas devem usar a mesma identidade.

## Histórico verificado
- v0.9.75: release `v0.9.75-ptbr-ver40`; documentação de release registra assinatura estável verificada.
- v0.9.72: release `v0.9.72-ptbr-ver40`; documentação de release registra assinatura estável verificada.
- v0.9.69: release `v0.9.69-ptbr-ver40`; documentação de release registra assinatura estável verificada.

## Procedimento obrigatório
1. Auditar os dois APKs originais da mesma versão e preservar os originais.
2. Restaurar a chave privada exclusivamente do secret Actions `BIOSHOCK_SIGNING_KEY_B64`.
3. Assinar ambos os APKs finais com a mesma chave privada original.
4. Validar a assinatura v2 e o fingerprint esperado nos dois APKs.
5. Registrar SHA-256 dos originais e dos finais, package, versionName, versionCode, ABI e resultados dos testes.
6. Publicar ARM32 e ARM64 juntos, com relatório `ASSINATURA-vX.Y.Z-PT-BR.md`.
7. Se qualquer verificação falhar, não publicar. Nunca gerar chave nova silenciosamente.

