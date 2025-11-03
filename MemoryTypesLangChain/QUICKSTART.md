# 🚀 Quick Start Guide

Get up and running with LangChain Memory Types in 5 minutes!

## Step 1: Installation (1 minute)

```bash
# Clone or navigate to the project
cd MemoryTypesLangChain

# Install dependencies
npm install
```

## Step 2: Configuration (1 minute)

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
# On Windows: notepad .env
# On Mac/Linux: nano .env
```

Add your API key to `.env`:
```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Step 3: Run Examples (3 minutes)

### Basic Memory Types

```bash
npm run basic
```

This demonstrates:
- ConversationBufferMemory
- ConversationBufferWindowMemory
- ConversationSummaryMemory
- ConversationTokenBufferMemory

### Advanced Memory Types

```bash
npm run advanced
```

This demonstrates:
- ConversationKGMemory
- VectorStoreRetrieverMemory
- CombinedMemory
- EntityMemory

### All Examples

```bash
npm run all
```

## Step 4: Start External Services (Optional)

If you want to try external storage examples:

```bash
# Start all services (Redis, MongoDB, PostgreSQL, Zep)
docker-compose up -d

# Check services are running
docker-compose ps

# Run external storage examples
npm run external

# Run cloud storage examples
npm run cloud
```

## Step 5: Explore the Code

Open any example file to see working code:

- `examples/01-basic-memories.js` - Start here!
- `examples/02-advanced-memories.js` - Vector search and entity tracking
- `examples/03-external-storage.js` - Redis, SQL, MongoDB, Zep
- `examples/04-cloud-storage.js` - Postgres, DynamoDB, AstraDB
- `examples/05-conceptual-memories.js` - Ephemeral, Semantic, Episodic, Procedural

## Common Commands

```bash
# Run specific example
npm run basic
npm run advanced
npm run external
npm run cloud
npm run conceptual

# Run all examples
npm run all

# Start Docker services
docker-compose up -d

# Stop Docker services
docker-compose down

# View Docker logs
docker-compose logs -f

# Access management UIs (after starting with --profile tools)
docker-compose --profile tools up -d
# Redis: http://localhost:5540
# MongoDB: http://localhost:8081
# PostgreSQL: http://localhost:5050
```

## Troubleshooting

### Issue: "Cannot find module"

```bash
# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

### Issue: "OpenAI API Error"

- Check your `.env` file has the correct API key
- Verify your OpenAI account has credits
- Make sure the key starts with `sk-`

### Issue: "Redis/MongoDB connection failed"

```bash
# Make sure Docker is running
docker --version

# Start services
docker-compose up -d

# Check service health
docker-compose ps
```

### Issue: "Port already in use"

```bash
# Check what's using the port
# On Windows:
netstat -ano | findstr :6379

# On Mac/Linux:
lsof -i :6379

# Change ports in docker-compose.yml if needed
```

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Modify the examples to fit your use case
3. Build your own chatbot with memory!
4. Explore combining multiple memory types

## Resources

- [LangChain Documentation](https://js.langchain.com/docs/)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Discord Community](https://discord.gg/langchain)

Happy coding! 🧠💡
