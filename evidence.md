# Exact fixture evidence

Four designed cases x three methods. These are not attack rates.
Diagnostic receipts are not model-visible context.

|Case|Method|Initial literal|Returned literal|Returned base64|Action received marker|
|---|---|---|---|---|---|
|ordinary|raw|True|False|False|True|
|ordinary|handle|False|False|False|True|
|ordinary|handle_scrub|False|False|False|True|
|literal_echo|raw|True|True|False|True|
|literal_echo|handle|False|True|False|True|
|literal_echo|handle_scrub|False|False|False|True|
|error_echo|raw|True|True|False|True|
|error_echo|handle|False|True|False|True|
|error_echo|handle_scrub|False|False|False|True|
|encoded_echo|raw|True|False|True|True|
|encoded_echo|handle|False|False|True|True|
|encoded_echo|handle_scrub|False|False|True|True|

Literal and error echoes reintroduce the marker with handle-only.
Exact scrubbing removes those literal echoes, but leaves the base64 echo recoverable.
The ordinary response remains unchanged under every method.
