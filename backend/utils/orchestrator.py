"""
Orchestrator utilities for coordinating all agents.

This module provides functions to:
- Coordinate agent workflows
- Manage task sequencing
- Handle errors and recovery
- Optimize token usage
- Implement caching
- Support batch processing
"""

import json
import hashlib
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from google.adk.runners import Runner
from google.adk import sessions
from agents.orchestrator_agent import orchestrator_agent

# Import all agent utilities
from utils.job_analyzer import job_analyzer
from utils.cv_tailoring import cv_tailoring
from utils.cover_letter_generator import cover_letter_generator
from utils.email_composer import email_composer
from utils.prompt_optimizer import prompt_optimizer
from utils.token_tracker import token_tracker
from utils.cv_cover_letter_analyzer import cv_cover_letter_analyzer


class WorkflowCache:
    """Simple in-memory cache for workflow results."""
    
    def __init__(self, ttl_seconds: int = 3600):
        """Initialize cache with TTL."""
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.ttl = timedelta(seconds=ttl_seconds)
    
    def _generate_key(self, key_type: str, *args) -> str:
        """Generate cache key."""
        key_string = f"{key_type}:{':'.join(str(arg) for arg in args)}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, key_type: str, *args) -> Optional[Dict[str, Any]]:
        """Get cached value."""
        key = self._generate_key(key_type, *args)
        if key in self.cache:
            entry = self.cache[key]
            if datetime.now() - entry['timestamp'] < self.ttl:
                return entry['data']
            else:
                del self.cache[key]
        return None
    
    def set(self, key_type: str, data: Dict[str, Any], *args) -> None:
        """Set cached value."""
        key = self._generate_key(key_type, *args)
        self.cache[key] = {
            'data': data,
            'timestamp': datetime.now()
        }
    
    def clear(self) -> None:
        """Clear all cache."""
        self.cache.clear()


class Orchestrator:
    """Orchestrator for coordinating all agents in job application workflow."""
    
    def __init__(self):
        """Initialize the orchestrator with cache."""
        session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=orchestrator_agent,
            session_service=session_service
        )
        self.cache = WorkflowCache(ttl_seconds=3600)  # 1 hour TTL
        self.workflow_stats = {
            'total_workflows': 0,
            'successful_workflows': 0,
            'failed_workflows': 0,
            'total_tokens': 0,
            'cached_operations': 0
        }
    
    async def generate_application_package(
        self,
        job_description: str,
        user_profile: Dict[str, Any],
        base_cv: str,
        job_id: Optional[int] = None,
        hr_profile_data: Optional[str] = None,
        cv_template_id: Optional[int] = None,
        cover_letter_template_id: Optional[int] = None,
        email_template_id: Optional[int] = None,
        use_cache: bool = True,
        base_cv_format: str = "text",
        base_cover_letter: Optional[str] = None,
        base_cover_letter_format: str = "text"
    ) -> Dict[str, Any]:
        """
        Generate complete application package (CV, cover letter, email).
        
        Coordinates all agents to generate tailored application documents.
        """
        workflow_id = f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        workflow_start = datetime.now()
        
        steps = []
        results = {}
        errors = []
        cached_steps = []
        total_tokens = 0
        
        try:
            # Step 1: Analyze job description
            job_analysis_result = await self._analyze_job_with_cache(
                job_description, user_profile, job_id, use_cache
            )
            steps.append(job_analysis_result['step'])
            if job_analysis_result['cached']:
                cached_steps.append('job_analysis')
            results['job_analysis'] = job_analysis_result['data']
            total_tokens += job_analysis_result['step'].get('tokens_used', 0)
            
            if job_analysis_result['step']['status'] == 'failed':
                raise Exception("Job analysis failed")
            
            job_analysis = job_analysis_result['data']
            
            # Step 2: Analyze CV and cover letter structure (if base documents provided)
            cv_structure_analysis = None
            cover_letter_structure_analysis = None
            
            if base_cv:
                try:
                    cv_structure_analysis = await cv_cover_letter_analyzer.analyze_cv_structure(
                        base_cv, base_cv_format
                    )
                    results['cv_structure_analysis'] = cv_structure_analysis
                except Exception as e:
                    print(f"Warning: Failed to analyze CV structure: {e}")
                    # Continue without structure analysis
            
            if base_cover_letter:
                try:
                    cover_letter_structure_analysis = await cv_cover_letter_analyzer.analyze_cover_letter_structure(
                        base_cover_letter, base_cover_letter_format
                    )
                    results['cover_letter_structure_analysis'] = cover_letter_structure_analysis
                except Exception as e:
                    print(f"Warning: Failed to analyze cover letter structure: {e}")
                    # Continue without structure analysis
            
            # Step 3: Get templates (can be done in parallel with analysis)
            templates = await self._get_templates(
                cv_template_id, cover_letter_template_id, email_template_id
            )
            results['templates'] = templates
            
            # Step 4: Generate documents in parallel (CV and cover letter only, skip email)
            cv_task = self._tailor_cv_with_cache(
                base_cv, job_description, job_analysis, user_profile,
                templates.get('cv_template'), job_id, use_cache, cv_structure_analysis
            )
            # Use base_cover_letter as the template (the actual uploaded cover letter)
            cover_letter_template_to_use = base_cover_letter if base_cover_letter else templates.get('cover_letter_template')
            
            # Extract company and job title from job analysis or job description
            company_name = None
            job_title = None
            if job_analysis:
                company_name = job_analysis.get('company')
                job_title = job_analysis.get('title')
            
            # If not in job_analysis, try to extract from job description
            if not company_name or not job_title:
                from utils.job_detector import detect_job_description
                job_info = detect_job_description(job_description)
                extracted = job_info.get('extracted_info', {})
                if not company_name:
                    company_name = extracted.get('company')
                if not job_title:
                    job_title = extracted.get('title')
            
            cover_letter_task = self._generate_cover_letter_with_cache(
                base_cv, job_description, job_analysis, user_profile,
                cover_letter_template_to_use, job_id, use_cache, cover_letter_structure_analysis,
                company_name, job_title
            )
            
            # Execute CV and cover letter in parallel (skip email)
            cv_result, cover_letter_result = await asyncio.gather(
                cv_task, cover_letter_task,
                return_exceptions=True
            )
            
            # Process CV result
            if isinstance(cv_result, Exception):
                errors.append(f"CV tailoring failed: {str(cv_result)}")
                steps.append({
                    'step_name': 'cv_tailoring',
                    'status': 'failed',
                    'error': str(cv_result)
                })
            else:
                steps.append(cv_result['step'])
                if cv_result['cached']:
                    cached_steps.append('cv_tailoring')
                results['tailored_cv'] = cv_result['data']
                total_tokens += cv_result['step'].get('tokens_used', 0)
            
            # Process cover letter result
            if isinstance(cover_letter_result, Exception):
                errors.append(f"Cover letter generation failed: {str(cover_letter_result)}")
                steps.append({
                    'step_name': 'cover_letter',
                    'status': 'failed',
                    'error': str(cover_letter_result)
                })
            else:
                steps.append(cover_letter_result['step'])
                if cover_letter_result['cached']:
                    cached_steps.append('cover_letter')
                results['cover_letter'] = cover_letter_result['data']
                total_tokens += cover_letter_result['step'].get('tokens_used', 0)
            
            # Skip email generation (not needed for demo)
            
            # Determine workflow status
            failed_steps = [s for s in steps if s.get('status') == 'failed']
            status = 'success' if not failed_steps else 'partial' if len(failed_steps) < len(steps) else 'failed'
            
            workflow_duration = (datetime.now() - workflow_start).total_seconds() * 1000
            
            # Update stats
            self.workflow_stats['total_workflows'] += 1
            if status == 'success':
                self.workflow_stats['successful_workflows'] += 1
            else:
                self.workflow_stats['failed_workflows'] += 1
            self.workflow_stats['total_tokens'] += total_tokens
            self.workflow_stats['cached_operations'] += len(cached_steps)
            
            return {
                'workflow_id': workflow_id,
                'status': status,
                'steps': steps,
                'results': results,
                'total_tokens': total_tokens,
                'total_duration_ms': workflow_duration,
                'cached_steps': cached_steps,
                'errors': errors
            }
            
        except Exception as e:
            workflow_duration = (datetime.now() - workflow_start).total_seconds() * 1000
            self.workflow_stats['total_workflows'] += 1
            self.workflow_stats['failed_workflows'] += 1
            
            return {
                'workflow_id': workflow_id,
                'status': 'failed',
                'steps': steps,
                'results': results,
                'total_tokens': total_tokens,
                'total_duration_ms': workflow_duration,
                'cached_steps': cached_steps,
                'errors': errors + [str(e)]
            }
    
    async def _analyze_job_with_cache(
        self,
        job_description: str,
        user_profile: Dict[str, Any],
        job_id: Optional[int],
        use_cache: bool
    ) -> Dict[str, Any]:
        """Analyze job with caching."""
        cache_key = ('job_analysis', job_description)
        
        if use_cache:
            cached = self.cache.get('job_analysis', job_description)
            if cached:
                return {
                    'data': cached,
                    'step': {
                        'step_name': 'job_analysis',
                        'agent': 'job_analyzer_agent',
                        'status': 'success',
                        'cached': True,
                        'tokens_used': 0,
                        'duration_ms': 0
                    },
                    'cached': True
                }
        
        start_time = datetime.now()
        try:
            # Optimize job description if too long
            optimized_job_desc = prompt_optimizer.optimize_job_description(job_description, max_length=2000)
            
            analysis = await job_analyzer.analyze_job_description(
                optimized_job_desc, user_profile
            )
            duration = (datetime.now() - start_time).total_seconds() * 1000
            
            # Estimate token usage (rough estimate: 1 token ≈ 4 characters)
            input_tokens = len(optimized_job_desc) // 4
            output_tokens = len(str(analysis)) // 4
            
            # Record token usage
            token_record = token_tracker.record_usage(
                agent_name='job_analyzer_agent',
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                operation='analyze_job_description',
                metadata={'job_id': job_id}
            )
            
            if use_cache:
                self.cache.set('job_analysis', analysis, job_description)
            
            return {
                'data': analysis,
                'step': {
                    'step_name': 'job_analysis',
                    'agent': 'job_analyzer_agent',
                    'status': 'success',
                    'cached': False,
                    'tokens_used': input_tokens + output_tokens,
                    'cost': token_record['cost'],
                    'duration_ms': duration
                },
                'cached': False
            }
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds() * 1000
            return {
                'data': None,
                'step': {
                    'step_name': 'job_analysis',
                    'agent': 'job_analyzer_agent',
                    'status': 'failed',
                    'error': str(e),
                    'duration_ms': duration
                },
                'cached': False
            }
    
    async def _tailor_cv_with_cache(
        self,
        base_cv: str,
        job_description: str,
        job_analysis: Dict[str, Any],
        user_profile: Dict[str, Any],
        template: Optional[str],
        job_id: Optional[int],
        use_cache: bool,
        cv_structure_analysis: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Tailor CV with caching."""
        cache_key = ('cv_tailoring', base_cv[:100], job_description[:100])
        
        if use_cache and job_id:
            cached = self.cache.get('cv_tailoring', job_id)
            if cached:
                return {
                    'data': cached,
                    'step': {
                        'step_name': 'cv_tailoring',
                        'agent': 'cv_tailoring_agent',
                        'status': 'success',
                        'cached': True,
                        'tokens_used': 0,
                        'duration_ms': 0
                    },
                    'cached': True
                }
        
        start_time = datetime.now()
        try:
            print(f"[ORCHESTRATOR] Tailoring CV...")
            print(f"[ORCHESTRATOR] Base CV length: {len(base_cv) if base_cv else 0}")
            print(f"[ORCHESTRATOR] Job description length: {len(job_description) if job_description else 0}")
            
            tailored = await cv_tailoring.tailor_cv_for_job(
                base_cv, job_description, job_analysis, user_profile, cv_structure_analysis
            )
            duration = (datetime.now() - start_time).total_seconds() * 1000
            print(f"[ORCHESTRATOR] CV tailored successfully in {duration}ms")
            
            if use_cache and job_id:
                self.cache.set('cv_tailoring', tailored, job_id)
            
            return {
                'data': tailored,
                'step': {
                    'step_name': 'cv_tailoring',
                    'agent': 'cv_tailoring_agent',
                    'status': 'success',
                    'cached': False,
                    'tokens_used': 0,
                    'duration_ms': duration
                },
                'cached': False
            }
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds() * 1000
            raise Exception(f"CV tailoring failed: {str(e)}")
    
    async def _generate_cover_letter_with_cache(
        self,
        base_cv: str,
        job_description: str,
        job_analysis: Dict[str, Any],
        user_profile: Dict[str, Any],
        template: Optional[str],
        job_id: Optional[int],
        use_cache: bool,
        cover_letter_structure_analysis: Optional[Dict[str, Any]] = None,
        company_name: Optional[str] = None,
        job_title: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate cover letter with caching."""
        if use_cache and job_id:
            cached = self.cache.get('cover_letter', job_id)
            if cached:
                return {
                    'data': cached,
                    'step': {
                        'step_name': 'cover_letter',
                        'agent': 'cover_letter_agent',
                        'status': 'success',
                        'cached': True,
                        'tokens_used': 0,
                        'duration_ms': 0
                    },
                    'cached': True
                }
        
        start_time = datetime.now()
        try:
            print(f"[ORCHESTRATOR] Generating cover letter with template: {template[:100] if template else 'None'}...")
            print(f"[ORCHESTRATOR] Template type: {type(template)}")
            print(f"[ORCHESTRATOR] Template length: {len(template) if template else 0}")
            print(f"[ORCHESTRATOR] Company: {company_name}, Job Title: {job_title}")
            
            cover_letter = await cover_letter_generator.generate_cover_letter(
                base_cv, job_description, user_profile, template, job_analysis, cover_letter_structure_analysis,
                company_name, job_title
            )
            duration = (datetime.now() - start_time).total_seconds() * 1000
            print(f"[ORCHESTRATOR] Cover letter generated successfully in {duration}ms")
            
            if use_cache and job_id:
                self.cache.set('cover_letter', cover_letter, job_id)
            
            return {
                'data': cover_letter,
                'step': {
                    'step_name': 'cover_letter',
                    'agent': 'cover_letter_agent',
                    'status': 'success',
                    'cached': False,
                    'tokens_used': 0,
                    'duration_ms': duration
                },
                'cached': False
            }
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds() * 1000
            raise Exception(f"Cover letter generation failed: {str(e)}")
    
    async def _compose_email_with_cache(
        self,
        job_description: str,
        job_analysis: Dict[str, Any],
        user_profile: Dict[str, Any],
        hr_profile_data: Optional[str],
        template: Optional[str],
        job_id: Optional[int],
        use_cache: bool
    ) -> Dict[str, Any]:
        """Compose email with caching."""
        if use_cache and job_id:
            cached = self.cache.get('email', job_id)
            if cached:
                return {
                    'data': cached,
                    'step': {
                        'step_name': 'email',
                        'agent': 'email_composer_agent',
                        'status': 'success',
                        'cached': True,
                        'tokens_used': 0,
                        'duration_ms': 0
                    },
                    'cached': True
                }
        
        start_time = datetime.now()
        try:
            # Analyze HR profile if provided
            hr_profile = None
            if hr_profile_data:
                try:
                    hr_profile = await email_composer.analyze_hr_profile(hr_profile_data)
                except Exception:
                    pass
            
            email = await email_composer.compose_email(
                job_description, user_profile, hr_profile, job_analysis, None, 'application', template
            )
            duration = (datetime.now() - start_time).total_seconds() * 1000
            
            if use_cache and job_id:
                self.cache.set('email', email, job_id)
            
            return {
                'data': email,
                'step': {
                    'step_name': 'email',
                    'agent': 'email_composer_agent',
                    'status': 'success',
                    'cached': False,
                    'tokens_used': 0,
                    'duration_ms': duration
                },
                'cached': False
            }
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds() * 1000
            raise Exception(f"Email composition failed: {str(e)}")
    
    async def _get_templates(
        self,
        cv_template_id: Optional[int],
        cover_letter_template_id: Optional[int],
        email_template_id: Optional[int]
    ) -> Dict[str, Optional[str]]:
        """Get templates (placeholder - would fetch from database)."""
        # In real implementation, would fetch from database
        return {
            'cv_template': None,
            'cover_letter_template': None,
            'email_template': None
        }
    
    async def batch_process_jobs(
        self,
        jobs: List[Dict[str, Any]],
        user_profile: Dict[str, Any],
        base_cv: str,
        use_cache: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Process multiple jobs in batch.
        
        Optimizes by reusing analysis and profile data.
        """
        results = []
        
        # Process jobs with limited concurrency to avoid overwhelming the system
        semaphore = asyncio.Semaphore(3)  # Max 3 concurrent workflows
        
        async def process_job(job_data: Dict[str, Any]):
            async with semaphore:
                return await self.generate_application_package(
                    job_description=job_data['description'],
                    user_profile=user_profile,
                    base_cv=base_cv,
                    job_id=job_data.get('job_id'),
                    hr_profile_data=job_data.get('hr_profile_data'),
                    use_cache=use_cache
                )
        
        tasks = [process_job(job) for job in jobs]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics."""
        return {
            **self.workflow_stats,
            'cache_size': len(self.cache.cache),
            'success_rate': (
                self.workflow_stats['successful_workflows'] / self.workflow_stats['total_workflows']
                if self.workflow_stats['total_workflows'] > 0 else 0
            )
        }
    
    def clear_cache(self) -> None:
        """Clear all cached data."""
        self.cache.clear()


# Global orchestrator instance
orchestrator = Orchestrator()

