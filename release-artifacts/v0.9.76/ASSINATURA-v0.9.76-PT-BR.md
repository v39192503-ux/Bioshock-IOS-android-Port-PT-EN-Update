# Registro de APKs e assinatura — BioShock Port v0.9.76 PT-BR

## Identidade de assinatura
- Certificado SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Fingerprint esperado obrigatório nas variantes atuais ARM32 e ARM64: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Secret Actions usado para recuperar a chave privada: `BIOSHOCK_SIGNING_KEY_B64` (valor secreto nunca publicado).
- Assinatura v2 validada; nenhuma chave nova foi gerada.

## Metadados Android — v0.9.76
- Package: `com.bioshockport.cloud`
- versionName: `0.9.76`
- versionCode: `976`
- minSdk: `29` (Android 10)
- targetSdk: `34`
- ARM32: `armeabi-v7a` — `BioShock-Port-cloud-v0.9.76-32bit-PT-BR-VER40.apk`
- ARM64: `arm64-v8a` — `BioShock-Port-cloud-v0.9.76-64bit-PT-BR-VER40.apk`
- Bibliotecas nativas: mesmas entradas e mesmos bytes dos APKs upstream correspondentes.

## APKs originais recebidos
- `BioShock-Port-cloud-v0.9.76.apk` — SHA-256: `dda9725e5861444de9d3a5bd56a18c63fab5e14d9ecd81ed00c2e8fb94f58b2e`
- `BioShock-Port-cloud-v0.9.76-64bit.apk` — SHA-256: `0ba01d3a58dec41d9f33e87a01c6e752e55e13b93e5ca96e5432c9fd1a78fde8`

## APKs PT-BR publicados
- `BioShock-Port-cloud-v0.9.76-32bit-PT-BR-VER40.apk` — SHA-256: `eb7eda9d3fc56e365bec44518a005f74ffd1d2ba7eef8c6ccdf1adc4e9fab974`
- `BioShock-Port-cloud-v0.9.76-64bit-PT-BR-VER40.apk` — SHA-256: `ea561282a2f569d2020194c2dc3cb8441baca6f1d29ef461bd04f0d6534e8539`

## Testes e integridade
- GitHub Actions run `49950888460`: success.
- Self-test ARM32: PASS.
- Self-test ARM64: PASS.
- Bloco de assinatura v2 e fingerprint nos dois APKs: PASS.
- Integridade ZIP/APK: PASS.
- Bibliotecas nativas: preservadas byte a byte.
- 28 novas traduções PT-BR; 58 strings de lógica/diagnóstico protegidas mantidas.
- Teste de instalação em aparelho: não realizado.

## Continuidade entre versões
- As releases PT-BR v0.7.97 até v0.9.76 examinadas usam o fingerprint estável atual `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`.
- Assets legados v0.7.14/v0.7.15 examinados usam o fingerprint anterior `9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b`. Foram mantidos intactos para não quebrar usuários antigos; não os re-assinar.
- Package e versionCode também precisam ser compatíveis para atualização sobre instalação existente; a igualdade do certificado, isoladamente, não garante instalação por cima.

## Regra permanente
Manter `BIOSHOCK_SIGNING_KEY_B64`, assinar as duas arquiteturas com a chave original e interromper a publicação se qualquer APK não corresponder ao fingerprint estável atual. Nunca publicar material privado.
