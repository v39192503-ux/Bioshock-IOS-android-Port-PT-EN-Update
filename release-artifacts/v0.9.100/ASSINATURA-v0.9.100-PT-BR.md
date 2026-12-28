# Registro de APKs e assinatura — BioShock Port v0.9.100 PT-BR

## Identidade de assinatura
- Certificado SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Fingerprint esperado e obrigatório em todas as variantes: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- GitHub Actions secret usado para recuperar a chave privada: `BIOSHOCK_SIGNING_KEY_B64` (o valor nunca é publicado).
- ARM32 e ARM64 foram verificados contra o mesmo certificado público.
- Assinatura v2 validada pelo patcher; não foi gerada chave nova.

## Metadados Android dos APKs originais
- BioShock-Port-v0.9.100.apk: package=com.bioshockport.app; versionName=0.9.100; versionCode=1000; minSdk=29; targetSdk=34; ABI=armeabi-v7a
- BioShock-Port-v0.9.100-64bit.apk: package=com.bioshockport.app; versionName=0.9.100; versionCode=1000; minSdk=29; targetSdk=34; ABI=arm64-v8a

## APKs originais recebidos
- BioShock-Port-v0.9.100.apk — SHA-256: 6abae1bc5186af8b88908cca2e652a927014e0ee5c7c7f484a934f589e6f4f78
- BioShock-Port-v0.9.100-64bit.apk — SHA-256: 65b104e6aae54ce47cce8a485b030d6f55b3db0ce106c227d2aa1bd601dfd339

## APKs PT-BR publicados
- BioShock-Port-cloud-v0.9.100-32bit-PT-BR-VER40.apk — SHA-256: 70aa5f3b4e46bc4d6f6836efd8bbe694efd43185c43054f364571ec4e5692584
- BioShock-Port-cloud-v0.9.100-64bit-PT-BR-VER40.apk — SHA-256: bbe8bc7c0f7869364cc1398c83ca8b4a77b664fa52ab818783ee80d7bd0bed4b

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
