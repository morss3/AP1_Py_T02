import os
import asyncio
import aiohttp

async def download_image(session, url, folder, results):
    try:
        filename = url.split("/")[-1]
        if filename == "":
            raise Exception("Нет имени файла")
        path = os.path.join(folder, filename)

        async with session.get(url) as response:
            if response.status == 200:
                content = await response.read()
                with open(path, "wb") as f:
                    f.write(content)
                results.append((url, "Успех"))
            else:
                results.append((url, "Ошибка"))
    except:
        results.append((url, "Ошибка"))

async def main():
    # Ввод пути
    while True:
        folder = input("Введите путь для сохранения изображений: ")

        if not os.path.exists(folder):
            try:
                os.makedirs(folder)
            except:
                print("Некорректный путь или нет доступа. Попробуйте снова.")
                continue

        if not os.access(folder, os.W_OK):
            print("Нет доступа для записи. Попробуйте другой путь.")
            continue

        break

    results = []
    tasks = []
    session = aiohttp.ClientSession()

    print("Введите ссылки (пустая строка — завершить ввод):")

    while True:
        url = input()
        if url == "":
            break
        # Сразу запускаем загрузку как асинхронную задачу
        task = asyncio.create_task(download_image(session, url, folder, results))
        tasks.append(task)

    # После пустой строки ждём, пока все задачи завершатся
    if tasks:
        print("Ожидание завершения всех загрузок...")
        await asyncio.gather(*tasks)

    await session.close()

    max_url_len = max(len(url) for url, _ in results) if results else 0
    # Вывод таблицы
    print("\nСводка об успешных и неуспешных загрузках\n")
    print("+" + "-"*(max_url_len+2) + "+" + "-"*8 + "+")
    print("| {:^{width_url}} | {:6} |".format("Ссылка", "Статус", width_url=max_url_len))
    print("+" + "-"*(max_url_len+2) + "+" + "-"*8 + "+")
    for url, status in results:
        print("| {:^{width_url}} | {:6} |".format(url, status, width_url = max_url_len))
    print("+" + "-"*(max_url_len+2) + "+" + "-"*8 + "+")

asyncio.run(main())
