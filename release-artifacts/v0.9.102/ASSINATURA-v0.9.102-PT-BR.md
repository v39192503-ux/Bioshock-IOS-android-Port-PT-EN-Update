# Registro de APKs e assinatura — BioShock Port v0.9.102 PT-BR

## Identidade de assinatura
- Certificado SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Fingerprint esperado e obrigatório em todas as variantes: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- GitHub Actions secret usado para recuperar a chave privada: `BIOSHOCK_SIGNING_KEY_B64` (o valor nunca é publicado).
- ARM32 e ARM64 foram verificados contra o mesmo certificado público.
- Assinatura v2 validada pelo patcher; não foi gerada chave nova.

## Metadados Android dos APKs originais
- BioShock-Port-v0.9.102-64bit.apk: package=com.bioshockport.cloud; versionName=0.9.102; versionCode=1002; minSdk=29; targetSdk=34; ABI=arm64-v8a
- BioShock-Port-v0.9.102.apk: package=com.bioshockport.cloud; versionName=0.9.102; versionCode=1002; minSdk=29; targetSdk=34; ABI=armeabi-v7a

## APKs originais recebidos
- BioShock-Port-v0.9.102.apk — SHA-256: e9b80c1a17b50449a81802c8329c7f20eda9e339c0a39a31f63e0909c4cee6ad
- BioShock-Port-v0.9.102-64bit.apk — SHA-256: adfa61e71f0f49c4e72015d8a68b904bba5cb9973dcedbe4d5a12a2e533c4730

## APKs PT-BR publicados
- BioShock-Port-cloud-v0.9.102-32bit-PT-BR-VER40.apk — SHA-256: 796c7871603a22e09002cc21df6bec04ca794d6c983efd171ff2fb1715579062
- BioShock-Port-cloud-v0.9.102-64bit-PT-BR-VER40.apk — SHA-256: 965b144589b9632dc0ad09623e26b9bb73232bfb39eb74c442d35bd9655e67d6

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
