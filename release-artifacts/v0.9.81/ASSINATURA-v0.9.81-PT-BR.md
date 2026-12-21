# Registro de APKs e assinatura — BioShock Port v0.9.81 PT-BR

## Identidade de assinatura
- Certificado SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Fingerprint esperado e obrigatório em todas as variantes: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- GitHub Actions secret usado para recuperar a chave privada: `BIOSHOCK_SIGNING_KEY_B64` (o valor nunca é publicado).
- ARM32 e ARM64 foram verificados contra o mesmo certificado público.
- Assinatura v2 validada pelo patcher; não foi gerada chave nova.

## Metadados Android dos APKs originais
- BioShock-Port-cloud-v0.9.81-64bit.apk: package=com.bioshockport.cloud; versionName=0.9.81; versionCode=981; minSdk=29; targetSdk=34; ABI=arm64-v8a
- BioShock-Port-cloud-v0.9.81.apk: package=com.bioshockport.cloud; versionName=0.9.81; versionCode=981; minSdk=29; targetSdk=34; ABI=armeabi-v7a

## APKs originais recebidos
- BioShock-Port-cloud-v0.9.81-64bit.apk — SHA-256: 81b3cc2743eca159365460d40bee256ab86f06b477d529d24fa925bb1df37607
- BioShock-Port-cloud-v0.9.81.apk — SHA-256: 0b21254393d70d1481ed74ee1229157fa9cf59f6894d91aafd6a99f8cfde7aac

## APKs PT-BR publicados
- BioShock-Port-cloud-v0.9.81-64bit-PT-BR-VER40.apk — SHA-256: c1fc00dfbb708e9c18df7842e92456fc3f1558f42ca87ad5a1d9a3e980dea09c
- BioShock-Port-cloud-v0.9.81-32bit-PT-BR-VER40.apk — SHA-256: 7d5e6a204e2184ee3a96f476e9fce87e622091cbca76998ea02238e60d55bd5c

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
