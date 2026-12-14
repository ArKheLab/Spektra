# Security Policy

English | [Türkçe](#güvenlik-politikası)

## Overview

Spektra is a student-led, AI-powered educational accessibility
project developed by Team ArKhe and hosted under ArKheLab.

We encourage responsible reporting of potential security
vulnerabilities and privacy-related issues.

## Supported Versions

Security reports are primarily considered for the latest
version of the project on the `main` branch.

| Version | Security Support |
| :--- | :--- |
| Latest main branch | Best-effort support |
| Previous versions | Not actively maintained |

## Reporting a Vulnerability

If you discover a potential security vulnerability, please
report it privately through GitHub.

[Report a vulnerability](https://github.com/ArKheLab/Spektra/security/advisories/new)

Please include the following information where applicable:

- Description of the vulnerability
- Affected component or file
- Steps to reproduce the issue
- Potential security impact
- Suggested remediation, if available

Please do not disclose sensitive vulnerability details
through public GitHub issues.

## Responsible Disclosure

We encourage security researchers to:

- Avoid accessing or modifying other users' data.
- Avoid disrupting application functionality.
- Protect confidential information.
- Allow reasonable time for investigation before disclosure.

As a student-led project, Spektra follows a best-effort
security maintenance approach. Fixed response times
and resolution deadlines are not guaranteed.

## API Keys and Sensitive Information

Never commit API keys, passwords, access tokens,
private keys, or other sensitive credentials.

If a credential is accidentally exposed, revoke or rotate
it immediately and report the incident privately.

## Privacy and External Services

Core color correction operates locally when the
application is run on the user's computer.

Optional AI interpretation uses Google Gemini
and may transmit educational material to an external service.

Users should avoid submitting sensitive or personally
identifiable information through external AI features.

For additional details, see the [project documentation](README.md).

## Security Tools

The repository uses GitHub security features, including:

- Dependabot
- CodeQL analysis
- Secret scanning
- Push protection
- Private vulnerability reporting

These tools help identify potential security issues
but do not guarantee the absence of vulnerabilities.

---

# Güvenlik Politikası

[English](#security-policy) | Türkçe

## Genel Bakış

Spektra, ArKhe Takımı tarafından geliştirilmiş ve
ArKheLab bünyesinde barındırılan, yapay zekâ destekli
bir eğitimde erişilebilirlik projesidir.

Potansiyel güvenlik açıklarının ve gizlilik sorunlarının
sorumlu bir şekilde bildirilmesini teşvik ediyoruz.

## Desteklenen Sürümler

Güvenlik bildirimleri öncelikli olarak projenin
`main` branch'indeki güncel sürümü için değerlendirilir.

| Sürüm | Güvenlik Desteği |
| :--- | :--- |
| Güncel main branch | Mevcut imkânlar ölçüsünde destek |
| Önceki sürümler | Aktif bakım yapılmamaktadır |

## Güvenlik Açığı Bildirimi

Potansiyel bir güvenlik açığı tespit ederseniz
lütfen GitHub üzerinden özel olarak bildirin.

[Güvenlik açığı bildir](https://github.com/ArKheLab/Spektra/security/advisories/new)

Mümkünse bildiriminizde aşağıdaki bilgilere yer verin:

- Güvenlik açığının açıklaması
- Etkilenen bileşen veya dosya
- Sorunun yeniden oluşturulma adımları
- Potansiyel güvenlik etkisi
- Varsa önerilen çözüm

Hassas güvenlik açığı bilgilerini herkese açık
GitHub Issues üzerinden paylaşmayın.

## Sorumlu Güvenlik Açığı Bildirimi

Güvenlik araştırmacılarından aşağıdaki ilkelere
uymalarını bekliyoruz:

- Başka kullanıcıların verilerine erişmemek veya değiştirmemek.
- Uygulamanın çalışmasını kesintiye uğratmamak.
- Gizli bilgileri korumak.
- Kamuya açıklamadan önce inceleme için makul süre tanımak.

Spektra bir öğrenci projesidir ve güvenlik bakımı
mevcut imkânlar ölçüsünde gerçekleştirilmektedir.

Belirli bir yanıt veya çözüm süresi garanti edilmemektedir.

## API Anahtarları ve Hassas Bilgiler

API anahtarları, parolalar, erişim tokenları,
özel anahtarlar ve diğer hassas kimlik bilgileri
repository'ye yüklenmemelidir.

Bir kimlik bilgisi yanlışlıkla yayımlanırsa
derhal iptal edilmeli veya yenilenmeli
ve durum özel olarak bildirilmelidir.

## Gizlilik ve Harici Servisler

Uygulama kullanıcının bilgisayarında çalıştırıldığında
temel renk düzeltme işlemleri yerel olarak gerçekleştirilir.

İsteğe bağlı yapay zekâ yorumlama özelliği
Google Gemini servisini kullanır ve eğitim materyallerini
harici bir servise gönderebilir.

Kişisel veya hassas bilgi içeren materyallerin
harici yapay zekâ özellikleriyle işlenmemesi önerilir.

Ayrıntılı bilgi için [proje dokümantasyonunu](README_TR.md)
inceleyebilirsiniz.

## Güvenlik Araçları

Repository içerisinde aşağıdaki GitHub
güvenlik özellikleri kullanılmaktadır:

- Dependabot
- CodeQL analizi
- Secret scanning
- Push protection
- Özel güvenlik açığı bildirimi

Bu araçlar potansiyel güvenlik sorunlarının
tespit edilmesine yardımcı olur ancak projenin
tamamen güvenli olduğunu garanti etmez.

---

**ArKheLab — Engineering Intelligence. Building What's Next.**
