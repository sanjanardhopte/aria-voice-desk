import asyncio

from dotenv import find_dotenv, load_dotenv

from aria.data.factory import create_order_repository


async def main() -> None:
    load_dotenv(find_dotenv(usecwd=True))
    repository = await create_order_repository()
    await repository.reset()
    print(f"reset orders using {type(repository).__name__}")


if __name__ == "__main__":
    asyncio.run(main())