# Asset manifest

JSON object: `{"version":1,"assets":[]}`. Each asset has an ID, status (planned, review, approved), GLB file path, source, rights, units (metres), reviewer and reviewedOn when approved. Optional fields: sourceBlend, referenceImages, location, triangleCount, textureBytes, collider, notes. Planned assets intentionally need no GLB yet.

The validator checks required fields; it does not prove geometry or rights. Only approved assets should ship in a release.
