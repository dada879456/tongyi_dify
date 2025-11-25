import threading
from queue import Queue
from typing import Any, Optional

import dashscope
from dashscope import SpeechSynthesizer
from dashscope.api_entities.dashscope_response import SpeechSynthesisResponse
from dashscope.audio.tts import ResultCallback, SpeechSynthesisResult
from dashscope.audio.tts_v2 import SpeechSynthesizer as SpeechSynthesizerV2
from dify_plugin.errors.model import CredentialsValidateFailedError, InvokeBadRequestError
from dify_plugin.interfaces.model.tts_model import TTSModel
from models._common import _CommonTongyi


class TongyiText2SpeechModel(_CommonTongyi, TTSModel):
    """
    Model class for Tongyi Speech to text model.
    """

    def _invoke(
        self, model: str, tenant_id: str, credentials: dict, content_text: str, voice: str, user: Optional[str] = None
    ) -> Any:
        """
        _invoke text2speech model

        :param model: model name
        :param tenant_id: user tenant id
        :param credentials: model credentials
        :param voice: model timbre
        :param content_text: text content to be translated
        :param user: unique user id
        :return: text translated to audio file
        """
        if not voice or voice not in [
            d["value"] for d in self.get_tts_model_voices(model=model, credentials=credentials)
        ]:
            voice = self._get_model_default_voice(model, credentials)
        return self._tts_invoke_streaming(model=model, credentials=credentials, content_text=content_text, voice=voice)

    def validate_credentials(self, model: str, credentials: dict, user: Optional[str] = None) -> None:
        """
        validate credentials text2speech model

        :param model: model name
        :param credentials: model credentials
        :param user: unique user id
        :return: text translated to audio file
        """
        try:
            self._tts_invoke_streaming(
                model=model,
                credentials=credentials,
                content_text="Hello Dify!",
                voice=self._get_model_default_voice(model, credentials),
            )
        except Exception as ex:
            raise CredentialsValidateFailedError(str(ex))

    def _tts_invoke_streaming(self, model: str, credentials: dict, content_text: str, voice: str) -> Any:
        """
        _tts_invoke_streaming text2speech model

        :param model: model name
        :param credentials: model credentials
        :param voice: model timbre
        :param content_text: text content to be translated
        :return: text translated to audio file
        """
        if credentials.get("use_international_endpoint", "false") == "true":
            dashscope.base_http_api_url = "https://dashscope-intl.aliyuncs.com/api/v1"

        word_limit = self._get_model_word_limit(model, credentials)
        audio_type = self._get_model_audio_type(model, credentials)
        sample_rate = self._get_model_property(model, credentials, "sample_rate", 16000)
        engine = self._get_model_property(model, credentials, "engine", "sambert")
        remote_model = self._get_model_property(model, credentials, "remote_model")
        try:
            audio_queue: Queue = Queue()
            callback = Callback(queue=audio_queue)

            def invoke_remote(content, v, api_key, cb, at, wl, sr, eng, remote):
                if len(content) < word_limit:
                    sentences = [content]
                else:
                    sentences = list(self._split_text_into_sentences(org_text=content, max_length=wl))
                for sentence in sentences:
                    cleaned = sentence.strip()
                    if not cleaned:
                        continue
                    if eng == "cosyvoice":
                        self._invoke_cosyvoice_stream(
                            remote_model or model, v, api_key, cb, at, sr, cleaned
                        )
                    else:
                        self._invoke_sampler_stream(
                            remote_model, v, api_key, cb, at, sr, cleaned
                        )

            threading.Thread(
                target=invoke_remote,
                args=(
                    content_text,
                    voice,
                    credentials.get("dashscope_api_key"),
                    callback,
                    audio_type,
                    word_limit,
                    sample_rate,
                    engine,
                    remote_model,
                ),
            ).start()
            while True:
                audio = audio_queue.get()
                if audio is None:
                    break
                yield audio
        except Exception as ex:
            raise InvokeBadRequestError(str(ex))

    @staticmethod
    def _process_sentence(sentence: str, credentials: dict, voice: str, audio_type: str):
        """
        _tts_invoke Tongyi text2speech model api

        :param credentials: model credentials
        :param sentence: text content to be translated
        :param voice: model timbre
        :param audio_type: audio file type
        :return: text translated to audio file
        """
        if credentials.get("use_international_endpoint", "false") == "true":
            dashscope.base_http_api_url = "https://dashscope-intl.aliyuncs.com/api/v1"
        response = dashscope.audio.tts.SpeechSynthesizer.call(
            model=voice,
            sample_rate=48000,
            api_key=credentials.get("dashscope_api_key"),
            text=sentence.strip(),
            format=audio_type,
        )
        if isinstance(response.get_audio_data(), bytes):
            return response.get_audio_data()

    def _get_model_property(self, model: str, credentials: dict, key: str, default: Any = None) -> Any:
        model_schema = self.get_model_schema(model, credentials)
        if not model_schema:
            return default
        model_properties = getattr(model_schema, "model_properties", None) or {}
        return model_properties.get(key, default)

    def _invoke_sampler_stream(
        self,
        remote_model: Optional[str],
        voice: str,
        api_key: str,
        callback: ResultCallback,
        audio_type: str,
        sample_rate: int,
        text: str,
    ) -> None:
        synth_model = remote_model or voice
        kwargs: dict[str, Any] = {
            "model": synth_model,
            "sample_rate": sample_rate,
            "api_key": api_key,
            "text": text,
            "callback": callback,
            "format": audio_type,
            "word_timestamp_enabled": True,
            "phoneme_timestamp_enabled": True,
        }
        if remote_model and remote_model != voice:
            kwargs["voice"] = voice
        SpeechSynthesizer.call(**kwargs)

    def _invoke_cosyvoice_stream(
        self,
        remote_model: str,
        voice: str,
        api_key: str,
        callback: ResultCallback,
        audio_type: str,
        sample_rate: int,
        text: str,
    ) -> None:
        cosy_synth = SpeechSynthesizerV2(
            model=remote_model,
            voice=voice,
            format=audio_type,
            sample_rate=sample_rate,
            api_key=api_key,
        )
        cosy_synth.streaming_call(
            text=text,
            callback=callback,
            word_timestamp_enabled=True,
            phoneme_timestamp_enabled=True,
        )


class Callback(ResultCallback):
    def __init__(self, queue: Queue):
        self._queue = queue

    def on_open(self):
        pass

    def on_complete(self):
        self._queue.put(None)
        self._queue.task_done()

    def on_error(self, response: SpeechSynthesisResponse):
        self._queue.put(None)
        self._queue.task_done()

    def on_close(self):
        self._queue.put(None)
        self._queue.task_done()

    def on_event(self, result: SpeechSynthesisResult):
        ad = result.get_audio_frame()
        if ad:
            self._queue.put(ad)
