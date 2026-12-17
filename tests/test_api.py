import asyncio
import importlib.util
import pathlib
import struct
import sys
import unittest

path = pathlib.Path(__file__).parents[1] / "custom_components/drobo_insights/api.py"
spec = importlib.util.spec_from_file_location("drobo_api", path)
api = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = api
spec.loader.exec_module(api)

def sample():
    slots = "".join(f"<n{i}><mSlotNumber>{i}</mSlotNumber><mStatus>{3 if i in (0,2,4) else 128}</mStatus><mPhysicalCapacity>{4000787030016 if i in (0,2,4) else 0}</mPhysicalCapacity><mErrorCount>0</mErrorCount></n{i}>" for i in range(6))
    return (f"<ESATMUpdate><mESAUpdateSignature>ESAINFO</mESAUpdateSignature><mSerial>test_serial</mSerial><mName>TestDrobo5N</mName><mModel>Drobo 5N</mModel><mVersion>4.3.1-8.126.117497</mVersion><mStatus>32768</mStatus><mTotalCapacityProtected>7826740346880</mTotalCapacityProtected><mUsedCapacityProtected>69892485120</mUsedCapacityProtected><mFreeCapacityProtected>7756847861760</mFreeCapacityProtected><mRelayoutCount>0</mRelayoutCount><mSlotCountExp>6</mSlotCountExp><mYellowThreshold>8500</mYellowThreshold><mRedThreshold>9500</mRedThreshold><mSlotsExp>{slots}</mSlotsExp></ESATMUpdate>").encode()

class ParserTests(unittest.TestCase):
    def test_good(self):
        data = api.parse_status(sample())
        self.assertEqual(data.health, "healthy")
        self.assertEqual(data.utilization, 0.89)
        self.assertEqual([s.status for s in data.slots],["online","empty","online","empty","online","empty"])
    def test_unknown(self):
        self.assertEqual(api.parse_status(sample().replace(b"32768", b"999")).health, "unknown")
    def test_failed_slot(self):
        self.assertEqual(api.parse_status(sample().replace(b"<mStatus>3</mStatus>", b"<mStatus>134</mStatus>",1)).health, "degraded")
    def test_malformed(self):
        with self.assertRaises(api.DroboError):
            api.parse_status(b"<bad>")
    def test_missing(self):
        with self.assertRaises(api.DroboError):
            api.parse_status(sample().replace(b"<mSlotCountExp>6</mSlotCountExp>",b"<mSlotCountExp>7</mSlotCountExp>"))

    def test_invalid_capacity(self):
        with self.assertRaises(api.DroboError):
            api.parse_status(sample().replace(b"69892485120", b"999999999999999"))
    def test_duplicate_slot(self):
        with self.assertRaises(api.DroboError):
            api.parse_status(sample().replace(b"<mSlotNumber>1</mSlotNumber>", b"<mSlotNumber>0</mSlotNumber>"))
    def test_model_and_slot_count_are_dynamic(self):
        xml = sample().replace(b"Drobo 5N", b"Example NAS").replace(b"<mSlotCountExp>6</mSlotCountExp>",b"<mSlotCountExp>7</mSlotCountExp>")
        xml = xml.replace(b"</mSlotsExp>", b"<n6><mSlotNumber>6</mSlotNumber><mStatus>128</mStatus><mPhysicalCapacity>0</mPhysicalCapacity></n6></mSlotsExp>")
        data = api.parse_status(xml)
        self.assertEqual(data.model, "Example NAS")
        self.assertEqual(len(data.slots),7)

class NetworkTests(unittest.IsolatedAsyncioTestCase):
    async def run_server(self, packet):
        async def serve(reader, writer):
            writer.write(packet[:10])
            await writer.drain()
            await asyncio.sleep(.01)
            writer.write(packet[10:])
            await writer.drain()
            writer.close()
            await writer.wait_closed()
        server = await asyncio.start_server(serve, "127.0.0.1", 0)
        async with server:
            return await api.async_get_status("127.0.0.1", server.sockets[0].getsockname()[1])
    async def test_packet(self):
        payload = sample() + b"\x00"
        packet = b"DRINASD\x00" + bytes.fromhex("01010000") + struct.pack(">I",len(payload)) + payload
        self.assertEqual((await self.run_server(packet)).health, "healthy")
    async def test_bad_header(self):
        with self.assertRaises(api.DroboError):
            await self.run_server(b"WRONG!!!"+b"\x00"*8)
    async def test_size_bound(self):
        with self.assertRaises(api.DroboError):
            await self.run_server(b"DRINASD\x00"+b"\x00"*4+struct.pack(">I",api.MAX_MESSAGE+1))
    async def test_truncated(self):
        with self.assertRaises(api.DroboError):
            await self.run_server(b"DRINASD\x00"+b"\x00"*4+struct.pack(">I",999)+b"x")

    async def test_read_only(self):
        observed = asyncio.get_running_loop().create_future()
        payload = sample()
        packet = b"DRINASD\x00" + b"\x00"*4 + struct.pack(">I",len(payload)) + payload
        async def serve(reader, writer):
            try:
                writer.write(packet)
                await writer.drain()
                received = await asyncio.wait_for(reader.read(), 2)
                if not observed.done():
                    observed.set_result(received)
            finally:
                writer.close()
                await writer.wait_closed()
        server = await asyncio.start_server(serve, "127.0.0.1", 0)
        async with server:
            await api.async_get_status("127.0.0.1", server.sockets[0].getsockname()[1])
            self.assertEqual(await asyncio.wait_for(observed, 3), b"")
