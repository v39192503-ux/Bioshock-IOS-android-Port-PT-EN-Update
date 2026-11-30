# BioShock Port — kit de localização e branding

Este kit contém scripts de patch e o glossário pt-BR para a interface do launcher/port. Não contém APKs originais ou arquivos de jogo.

## Correções aplicadas

- Idioma Android pt: textos de interface em português brasileiro.
- Qualquer outro idioma: textos originais em inglês.
- Escopo: LauncherActivity, BioShockActivity e QuickMenu.
- Rótulo do app: BioShock.
- versionName: sufixo Port (cloud).
- Ícone: PNG 192×192, recorte central de 3% em cada borda.
- Valores gráficos internos fit, stretch, zoom e off são preservados.

## Variantes atuais (latest 0.7.17)

| Fonte | versionCode | Android mínimo | Target | ABI | Tamanho original |
|---|---:|---:|---:|---|---:|
| 0.7.17 ARM64 | 717 | 29 | 34 | arm64-v8a | 5.509.135 bytes |
| 0.7.17 ARM32 | 717 | 29 | 34 | armeabi-v7a | 3.178.690 bytes |
| 0.7.14 ARM64 | 714 | 29 | 34 | arm64-v8a | 5.485.239 bytes |
| 0.7.14 ARM32 | 714 | 29 | 34 | armeabi-v7a | 3.163.210 bytes |
| 0.7.2 Android 8 ARM32 | 702 | 26 | 34 | armeabi-v7a | 2.978.354 bytes |

As variantes 0.7.17 usam o pacote com.bioshockport.cloud; builds anteriores permanecem preservados.

## Correções da atualização 0.7.17

- 260 strings do glossário encontradas e localizadas em cada variante.
- Assinatura mantida com a chave VER40 já usada no release 0.7.15 (SHA-256 do certificado: 9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b).
- Bibliotecas nativas preservadas; tamanhos finais iguais aos APKs upstream.

## Estado de build e validação

- As três fontes foram decodificadas com Apktool 3.0.3.
- A localização e branding foram aplicados e recompilados.
- Os três APKs unsigned passaram pela validação estática: package, versionCode, min/target SDK, ABI, label, versionName, integridade ZIP, helper LocaleStrings, ícone PNG e hashes das bibliotecas nativas.
- Os originais locais estão preservados e os hashes correspondem às fontes.
- Não houve teste de execução em aparelho Android.
- A auditoria ainda lista literais não traduzidos (179 nas variantes 0.7.14 e 129 na 0.7.2); muitos são identificadores técnicos, códigos, caminhos, formatos e símbolos. A cobertura visual total precisa de revisão em aparelho.

## Assinatura e tamanho

O build unsigned está abaixo do tamanho original nas três variantes. A rotina fit_and_sign.py alinha, assina e usa padding inerte para atingir exatamente o tamanho original. Se o APK assinado ultrapassar o alvo, ela aborta sem remover conteúdo funcional.

Uma chave local foi criada fora do projeto e a senha está protegida por DPAPI do Windows. O script local build-work/sign_outputs.ps1 assina, ajusta o tamanho e executa validação final. Esse script não é incluído no Git e os APKs não são commitados.

## Dependências usadas

- Java 17
- Apktool 3.0.3
- Android Build-Tools 35.0.0 (aapt, zipalign, apksigner)
- Python 3.15 e Pillow 13 em venv local

## Arquivos

- tools/localize_ui.py — injeta chamadas ao helper LocaleStrings.
- tools/audit_untranslated.py — audita literais fora do glossário.
- tools/apply_branding.py — rótulo, versionName e ícone.
- tools/fit_and_sign.py — alinhamento, assinatura, tamanho exato e verificações.
- tools/validate_apk.py — valida metadados, bibliotecas, helper, ícone, assinatura e alinhamento.
- translation.json — glossário.
- profiles/current-variants.json — metadados e hashes das fontes e saídas unsigned.

Não publique APKs, bibliotecas nativas ou arquivos do jogo sem autorização e direitos de redistribuição.
