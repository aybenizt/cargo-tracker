# API Usage (cURL)

Assumes the server is running on `http://localhost:8000`.

## Health check
```bash
curl http://localhost:8000/health
```

## Create a cargo item
```bash
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"sendernam":"S","recipnam":"R","recipaddr":"Addr","owner":"Owner"}'
```

## List items
```bash
curl http://localhost:8000/items
```

## Get a single item
```bash
curl http://localhost:8000/items/CI00000001
```

## Update an item
```bash
curl -X PUT http://localhost:8000/items/CI00000001 \
  -H "Content-Type: application/json" \
  -d '{"recipient_address":"New Address"}'
```

## Mark item complete
```bash
curl -X POST http://localhost:8000/items/CI00000001/complete
```

## Create a container
```bash
curl -X POST http://localhost:8000/containers \
  -H "Content-Type: application/json" \
  -d '{"cid":"CONT1","description":"Truck","type":"Truck","loc":[0,0]}'
```

## Load items into a container
```bash
curl -X POST http://localhost:8000/containers/CONT1/items \
  -H "Content-Type: application/json" \
  -d '{"items":["CI00000001"]}'
```

## Unload a specific item
```bash
curl -X DELETE http://localhost:8000/containers/CONT1/items/CI00000001
```

## Move container location
```bash
curl -X PUT http://localhost:8000/containers/CONT1 \
  -H "Content-Type: application/json" \
  -d '{"loc":[10.5,20.5]}'
```

## List containers
```bash
curl http://localhost:8000/containers
```

## Container contents
```bash
curl http://localhost:8000/containers/CONT1/items
```

## Item status snapshot (all items)
```bash
curl http://localhost:8000/status/items
```

## Item status with a view rectangle and explicit IDs
```bash
curl -X POST http://localhost:8000/status/items \
  -H "Content-Type: application/json" \
  -d '{"items":["CI00000001"],"view":{"top":90,"left":-180,"bottom":-90,"right":180}}'
```
