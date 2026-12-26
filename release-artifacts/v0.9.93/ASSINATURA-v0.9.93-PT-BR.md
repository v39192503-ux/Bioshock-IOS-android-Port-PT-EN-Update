# Registro de APKs e assinatura — BioShock Port v0.9.93 PT-BR

## Identidade de assinatura
- Certificado SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Fingerprint esperado e obrigatório em todas as variantes: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- GitHub Actions secret usado para recuperar a chave privada: `BIOSHOCK_SIGNING_KEY_B64` (o valor nunca é publicado).
- ARM32 e ARM64 foram verificados contra o mesmo certificado público.
- Assinatura v2 validada pelo patcher; não foi gerada chave nova.

## Metadados Android dos APKs originais
- BioShock-Port-cloud-v0.9.93.apk: package=com.bioshockport.cloud; versionName=0.9.93; versionCode=993; minSdk=29; targetSdk=34; ABI=armeabi-v7a
- BioShock-Port-cloud-v0.9.93-64bit.apk: package=com.bioshockport.cloud; versionName=0.9.93; versionCode=993; minSdk=29; targetSdk=34; ABI=arm64-v8a

## APKs originais recebidos
- BioShock-Port-cloud-v0.9.93.apk — SHA-256: a63c9be40931daee006b09b0c32ed181a72a94c20d20f79c54e49ff198f4f862
- BioShock-Port-cloud-v0.9.93-64bit.apk — SHA-256: 2be6e4258f6c5302e0d797134993a832bc1bff08916d322ca2491b9772c1aeb0

## APKs PT-BR publicados
- BioShock-Port-cloud-v0.9.93-64bit-PT-BR-VER40.apk — SHA-256: 8238f7a2a1351881e75228786c39741c4dae1afcf305201565fcd74c29117128
- BioShock-Port-cloud-v0.9.93-32bit-PT-BR-VER40.apk — SHA-256: b3f49742393034ba9f76ba0dafe111442de755c1fec3afcd79aad3cd7936d87a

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
