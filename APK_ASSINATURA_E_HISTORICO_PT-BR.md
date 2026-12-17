# Histórico de APKs e identidade de assinatura — BioShock PT-BR | By VER40

Este registro é cumulativo. Cada atualização deve registrar ambos os APKs, hashes de entrada/saída, metadados Android, ABI, certificado, testes e relatório da Release. Nunca inserir chave privada, senha ou valor de secret.

## Identidade estável atual — versões v0.7.97 em diante
- Fingerprint SHA-256: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- GitHub Actions secret: `BIOSHOCK_SIGNING_KEY_B64` (somente o nome; valor não publicável).
- Certificado público: `patch-kit/bioshock_patcher_project/signing/signing_cert.pem`.
- A chave privada original é recuperada pelo workflow; certificado público não assina APKs.
- As duas arquiteturas e todas as novas versões compatíveis devem usar essa identidade.

## Histórico de assinatura legado — versões anteriores a v0.7.97
- Fingerprint observado: `9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b`.
- 7 assets APK de releases históricas v0.7.14/v0.7.15 (incluindo cópias republicadas em tags antigas) usam essa identidade diferente.
- Não re-assinar nem substituir esses APKs históricos: isso quebraria a atualização para usuários que ainda têm instalações assinadas pelo certificado legado.
- Não misturar esses APKs legados com a linha atual. A partir de v0.7.97, a identidade estável atual acima foi confirmada.

## Auditoria retroativa dos assets de Release
- 26 APKs PT-BR de v0.7.97, v0.8.1, v0.8.6, v0.8.7, v0.9.1, v0.9.13, v0.9.34, v0.9.55, v0.9.60, v0.9.69, v0.9.72, v0.9.75 e v0.9.76: fingerprint atual confirmado.
- 7 assets antigos de v0.7.14/v0.7.15: fingerprint legado confirmado; preservados sem alteração.
- Nenhum dos 33 APKs verificados apresentou erro de leitura do bloco de assinatura v2.

## BioShock Port v0.9.76 — PT-BR

## Metadados Android — v0.9.76
- Package: `com.bioshockport.cloud`
- versionName: `0.9.76`
- versionCode: `976`
- minSdk: `29` (Android 10)
- targetSdk: `34`
- ARM32: `armeabi-v7a` — `BioShock-Port-cloud-v0.9.76-32bit-PT-BR-VER40.apk`
- ARM64: `arm64-v8a` — `BioShock-Port-cloud-v0.9.76-64bit-PT-BR-VER40.apk`
- Bibliotecas nativas: mesmas entradas e mesmos bytes dos APKs upstream correspondentes.

### APKs originais recebidos
- `BioShock-Port-cloud-v0.9.76.apk` — SHA-256: `dda9725e5861444de9d3a5bd56a18c63fab5e14d9ecd81ed00c2e8fb94f58b2e`
- `BioShock-Port-cloud-v0.9.76-64bit.apk` — SHA-256: `0ba01d3a58dec41d9f33e87a01c6e752e55e13b93e5ca96e5432c9fd1a78fde8`

### APKs PT-BR publicados
- `BioShock-Port-cloud-v0.9.76-32bit-PT-BR-VER40.apk` — SHA-256: `eb7eda9d3fc56e365bec44518a005f74ffd1d2ba7eef8c6ccdf1adc4e9fab974`
- `BioShock-Port-cloud-v0.9.76-64bit-PT-BR-VER40.apk` — SHA-256: `ea561282a2f569d2020194c2dc3cb8441baca6f1d29ef461bd04f0d6534e8539`

### Verificações
- GitHub Actions: `success` — run `49950888460`.
- Par ARM32 + ARM64: validado, mesma versão e package.
- Self-tests independentes: PASS nos dois APKs.
- Assinatura v2: PASS nos dois APKs; fingerprint igual ao estável atual.
- Bibliotecas nativas: preservadas byte a byte.
- 28 novas traduções PT-BR revisadas; 58 strings protegidas permaneceram inalteradas.
- Teste de instalação em aparelho: não realizado.
- Release: https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/tag/v0.9.76-ptbr-ver40

## Procedimento obrigatório para futuras versões
1. Receber exatamente os APKs ARM32 e ARM64 originais da mesma versão.
2. Preservar os originais e auditar package, versionName, versionCode, ABI e bibliotecas.
3. Recuperar a chave privada exclusivamente de `BIOSHOCK_SIGNING_KEY_B64`.
4. Assinar ambos com a chave original; nunca criar chave nova numa atualização normal.
5. Verificar assinatura v2 e fingerprint nos dois APKs antes de publicar.
6. Registrar hashes SHA-256 dos originais e finais, metadados, testes e relatório individual da versão.
7. Publicar os dois APKs juntos; se qualquer verificação falhar, interromper.
8. Não re-assinar versões históricas que pertencem à identidade legada.
