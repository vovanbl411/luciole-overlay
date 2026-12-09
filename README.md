# Оверлей Luciole

[English](README.en.md)

Оверлей содержит `gui-apps/luciole` для `~amd64`. Luciole — файловый менеджер
для Wayland.


<!-- luciole-versions:start -->
| Пакет | Назначение |
| --- | --- |
| `gui-apps/luciole-1.1.0` | Текущий стабильный релиз |
| `gui-apps/luciole-1.0.0_pre20261207160647` | Предыдущая версия для отката |
<!-- luciole-versions:end -->

## Подключение и установка

На Gentoo amd64 для синхронизации нужен Git. Репозиторий `gentoo` должен быть
подключён как основной репозиторий оверлея. С правами администратора добавьте
секцию в `/etc/portage/repos.conf/luciole-overlay.conf`, если `repos.conf` —
каталог, или в `/etc/portage/repos.conf`, если это файл.

```ini
[luciole-overlay]
location = /var/db/repos/luciole-overlay
sync-type = git
sync-uri = https://github.com/vovanbl411/luciole-overlay.git
auto-sync = yes
```

Выполните `emaint sync -r luciole-overlay` с правами администратора. Portage
загрузит оверлей в `/var/db/repos/luciole-overlay`. Параметр `auto-sync`
включает его в обычную синхронизацию репозиториев Portage.

В профиле `amd64` разрешите ключевое слово `~amd64` для Luciole. Добавьте запись
в `/etc/portage/package.accept_keywords/luciole`, если `package.accept_keywords` —
каталог, или в `/etc/portage/package.accept_keywords`, если это файл.

```text
gui-apps/luciole::luciole-overlay ~amd64
```

Сначала проверьте план установки. Если Portage сообщит о недостающих ключевых
словах или настройках USE, проверьте зависимости и добавьте только те записи,
которые нужны вашему профилю. Ebuild требует `dev-libs/wayland-protocols`
версии 1.49 или новее. [Требования к сборке и сеансу](#сборка-и-требования-к-сеансу)

```sh
emerge --pretend --verbose gui-apps/luciole::luciole-overlay
```

Когда зависимости разрешатся, запустите установку с правами администратора.
Portage покажет план и запросит подтверждение.

```sh
emerge --ask --verbose gui-apps/luciole::luciole-overlay
```

## Настройка Luciole

USE-флаги `bat` и `bubblewrap` включены по умолчанию. Чтобы убрать зависимости
для обеих функций, добавьте строку в `/etc/portage/package.use/luciole`,
если `package.use` — каталог, или в `/etc/portage/package.use`, если это файл.
Если хотите сохранить одну из функций, опустите её флаг в этой строке.
После изменения флагов повторите команду установки. Флаг `test` включает
тесты Meson.
[Дополнительные функции](#дополнительные-функции)

```text
gui-apps/luciole::luciole-overlay -bat -bubblewrap
```

Чтобы приложения использовали Luciole в диалогах открытия и сохранения файлов,
установите `sys-apps/xdg-desktop-portal` и добавьте строку
`org.freedesktop.impl.portal.FileChooser=luciole` в секцию `[preferred]`
пользовательской конфигурации порталов вашего сеанса. Сохраните остальные
записи конфигурации и войдите в сеанс заново.
[Руководство Luciole по настройке FileChooser](https://github.com/noctalia-dev/luciole/blob/cee9d89f85be28be2a7439f300edaccf13da9454/docs/user/file-picker.md)

## Обновление и откат

Синхронизируйте оверлей командой `emaint sync -r luciole-overlay`, затем
повторите проверку плана и установку. Для отката подставьте в обе команды
точный атом версии, которая ещё есть в оверлее. Например,
`=gui-apps/luciole-1.0.0_pre20261207160647::luciole-overlay` подходит, пока
этот снимок доступен. Чтобы последующие обновления сохранили выбранную
версию, замаскируйте более новые версии в `/etc/portage/package.mask`.

## Источники и обновления

Оверлей хранит текущий стабильный релиз и предыдущую версию для отката.
Ebuild закрепляет полный SHA коммита в `MY_COMMIT` и URL архива. При обычной
ротации прежняя текущая версия становится версией для отката; старый снимок
удаляется только при ротации. Проверяются тег, `VERSION`, история и изменения
файлов упаковки и лицензий.

[Автоматизация](docs/AUTOMATION.md) · [CI и безопасность](docs/CI_AND_SECURITY.md)

## Сборка и требования к сеансу

Для сборки нужны компилятор C++23 и стандартная библиотека с поддержкой
`std::print`, `std::expected` и `std::move_only_function`. Разработчики
Luciole проверили GCC/libstdc++ 16.2. Минимальную версию компилятора ещё
предстоит проверить сборкой.

Для работы нужны драйвер EGL/OpenGL ES с поддержкой Wayland и сеансовая шина
D-Bus. Для корзины требуется GVfs. Для использования Luciole в качестве диалога
выбора файлов нужны `sys-apps/xdg-desktop-portal` и выбор бэкенда `luciole`
в настройках сеанса.

В Gentoo GdkPixbuf использует собственные загрузчики изображений, а поддержка
Glycin отключена. USE-флаг `test` включает тесты Meson. По документации
Luciole, одному из тестов нужен Glycin для чтения ICO со встроенным PNG.

## Дополнительные функции

| Функция | Пакет или настройка Gentoo |
| --- | --- |
| SFTP, SMB, WebDAV | Для нужного протокола включите `sftp`, `samba` или `http` у `gnome-base/gvfs`. Для защищённого WebDAV нужен `net-libs/glib-networking[ssl]`. |
| Обнаружение узлов через DNS-SD | `gnome-base/gvfs[zeroconf]` и работающая служба Avahi |
| Монтирование устройств и разблокировка LUKS | `gnome-base/gvfs[udisks]` и работающая служба UDisks2 |
| Эскизы и метаданные медиафайлов | `media-video/ffmpeg`, для ленты кадров видео — `media-video/ffmpegthumbnailer[png]` |
| Изолированный запуск сторонних XDG thumbnailers | USE-флаг `bubblewrap` (включён по умолчанию) добавляет `sys-apps/bubblewrap`; нужна работающая изоляция namespaces. При отключении флага Luciole всё равно может использовать уже установленный `bwrap`. |
| Подсветка синтаксиса в текстовом предпросмотре | USE-флаг `bat` (включён по умолчанию) добавляет `sys-apps/bat`. При отключении флага Luciole всё равно может использовать уже установленный `bat`. |
| Эскизы и метаданные PDF | `app-text/poppler[utils]` |
| Зашифрованные архивы 7z | `app-arch/7zip` |
| Изображения WebP, AVIF/HEIF и JPEG XL | Соответственно `gui-libs/gdk-pixbuf-loader-webp`, `media-libs/libheif[gdk-pixbuf]` и `media-libs/libjxl[gdk-pixbuf]` |

[Документация Luciole по сборке пакетов в ветке main](https://github.com/noctalia-dev/luciole/blob/main/PACKAGING.md)
