"""Function boundaries for the application changes. See README for source pins."""
from __future__ import annotations


def chat(client, model, messages, conversation_id):
    answer = client.chat.completions.create(model=model, messages=messages)
    return answer.choices[0].message.content


def embed(client, model, text, conversation_id):
    response = client.embeddings.create(model=model, input=text)
    return response.data[0].embedding


def retrieve(store, index, query, conversation_id):
    return store.search(index, query, limit=3)


# OpenAI Agents SDK, examples/customer_service/main.py, without decorator (agents.LICENSE).
async def update_seat(
    context: RunContextWrapper[AirlineAgentContext], confirmation_number: str, new_seat: str
) -> str:
    """
    Update the seat for a given confirmation number.

    Args:
        confirmation_number: The confirmation number for the flight.
        new_seat: The new seat to update to.
    """
    # Update the context based on the customer's input
    context.context.confirmation_number = confirmation_number
    context.context.seat_number = new_seat
    # Ensure that the flight number has been set by the incoming handoff
    assert context.context.flight_number is not None, "Flight number is required"
    return f"Updated seat to {new_seat} for confirmation number {confirmation_number}"


def stream_reply(client, model, messages, conversation_id):
    for chunk in client.stream(model, messages):
        yield chunk


def run_agent(agent, question, conversation_id):
    return agent.invoke(question)


# Copyright 2018 Google LLC, Apache-2.0 (demo.LICENSE). Method extracted and dedented.
def ListRecommendations(self, request, context):
    max_responses = 5
    # fetch list of products from product catalog stub
    cat_response = product_catalog_stub.ListProducts(demo_pb2.Empty())
    product_ids = [x.id for x in cat_response.products]
    filtered_products = list(set(product_ids)-set(request.product_ids))
    num_products = len(filtered_products)
    num_return = min(max_responses, num_products)
    # sample list of indicies to return
    indices = random.sample(range(num_products), num_return)
    # fetch product ids from indices
    prod_list = [filtered_products[i] for i in indices]
    logger.info("[Recv ListRecommendations] product_ids={}".format(prod_list))
    # build and return response
    response = demo_pb2.ListRecommendationsResponse()
    response.product_ids.extend(prod_list)
    return response


def queue_lookup(pool, find, item):
    return pool.submit(find, item)


def send_job(bus, headers, item):
    bus.publish(item, headers)


def receive_job(headers, item, apply):
    return apply(item)


def log_order(logger, order_id):
    logger.info("order ready", extra={"order_id": order_id})


def finish_job(process, provider):
    return process()


def record_checkout(counter, tenant, plan, region, release):
    counter.add(1, {"tenant": tenant, "plan": plan})


def cache_lookup(cache, key, tenant, flag):
    return cache.get(key)


def read_cart(fetch, products):
    return [fetch(p) for p in products]


def charge(gateway, amount, currency, method):
    return gateway.pay(amount, currency, method)


def record_duration(histogram, ms, request_id, route, version):
    histogram.record(ms, {"request_id": request_id, "route": route})


def dispatch(send, queue, attempt, msg_id):
    return send(queue, msg_id)


def availability(events):
    return sum(e["status"] < 500 for e in events) / len(events)


def latency(durations):
    return sum(ms < 500 for ms in durations) / len(durations)


def pooled(services):
    return sum(g / n for g, n in services) / len(services)


def burn(good, total, target):
    return (total - good) / total


def page(short, long):
    return max(short, long) >= 14.4


def remaining(eligible, bad, target):
    return eligible * (1 - target) - bad
