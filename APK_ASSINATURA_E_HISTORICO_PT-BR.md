# Histórico de APKs e identidade de assinatura — BioShock PT-BR | By VER40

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

